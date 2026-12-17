"""Fine-tune a pretrained encoder for ordinal-score regression; choose checkpoint on validation only."""
import argparse, json, random, time
from pathlib import Path
import numpy as np
import pandas as pd
from aes.metrics import evaluate, scores

def main():
    import torch
    from torch.utils.data import Dataset, DataLoader
    from transformers import AutoTokenizer, AutoModelForSequenceClassification, get_linear_schedule_with_warmup, set_seed
    p=argparse.ArgumentParser()
    p.add_argument("--data", type=Path, required=True); p.add_argument("--out",type=Path,required=True)
    p.add_argument("--model",default="google-bert/bert-base-uncased")
    p.add_argument("--revision",default="main",help="Pin an upstream commit hash for real experiments.")
    p.add_argument("--epochs",type=int,default=3); p.add_argument("--batch-size",type=int,default=8)
    p.add_argument("--max-length",type=int,default=512); p.add_argument("--lr",type=float,default=2e-5)
    p.add_argument("--seed",type=int,default=42); p.add_argument("--min-group-n",type=int,default=30)
    p.add_argument("--device", choices=["auto","cpu","cuda","mps"], default="auto",
                   help="Auto prefers CUDA, then Apple MPS, then CPU; choose CPU for a fallback run.")
    p.add_argument("--log-every", type=int, default=50, help="Print progress every N training batches.")
    a=p.parse_args()
    if a.epochs<1 or a.batch_size<1 or not 2<=a.max_length<=512: p.error("Invalid training parameters")
    set_seed(a.seed); torch.manual_seed(a.seed)
    if a.log_every < 1: p.error("--log-every must be positive")
    mps_available = getattr(torch.backends, "mps", None) is not None and torch.backends.mps.is_available()
    selected_device = a.device
    if selected_device == "auto":
        selected_device = "cuda" if torch.cuda.is_available() else ("mps" if mps_available else "cpu")
    if selected_device == "cuda" and not torch.cuda.is_available(): p.error("CUDA is unavailable")
    if selected_device == "mps" and not mps_available: p.error("Apple MPS is unavailable")
    device=torch.device(selected_device)
    print(f"Using device: {device}", flush=True)
    tr=pd.read_csv(a.data/"train.csv"); va=pd.read_csv(a.data/"validation.csv")
    tokenizer=AutoTokenizer.from_pretrained(a.model,revision=a.revision)
    model=AutoModelForSequenceClassification.from_pretrained(a.model,revision=a.revision,num_labels=1,problem_type="regression").to(device)
    class Essays(Dataset):
        def __init__(self,df): self.df=df
        def __len__(self):return len(self.df)
        def __getitem__(self,i):return str(self.df.iloc[i].text),float(self.df.iloc[i].score)
    def collate(batch):
        texts,labels=zip(*batch)
        x=tokenizer(list(texts),truncation=True,max_length=a.max_length,padding=True,return_tensors="pt")
        return x,torch.tensor(labels,dtype=torch.float32)
    def loader(df,shuffle=False):
        return DataLoader(Essays(df),batch_size=a.batch_size,shuffle=shuffle,collate_fn=collate,
                          generator=torch.Generator().manual_seed(a.seed))
    train_loader=loader(tr,True); opt=torch.optim.AdamW(model.parameters(),lr=a.lr)
    steps=len(train_loader)*a.epochs
    sched=get_linear_schedule_with_warmup(opt,num_warmup_steps=int(.1*steps),num_training_steps=steps)
    def predict(df,network):
        network.eval(); out=[]
        with torch.no_grad():
            for x,_ in loader(df):
                v=network(**{k:v.to(device) for k,v in x.items()}).logits.squeeze(-1)
                out.extend(v.cpu().tolist())
        return np.asarray(out)
    a.out.mkdir(parents=True,exist_ok=True)
    best=-float("inf"); logs=[]; ckpt=a.out/"model"
    print(f'Training {len(tr)} essays, {len(va)} validation essays, {len(train_loader)} batches/epoch, {a.epochs} epochs', flush=True)
    start=time.monotonic()
    for epoch in range(a.epochs):
        model.train(); losses=[]
        for batch_idx,(x,y) in enumerate(train_loader,1):
            opt.zero_grad()
            outputs=model(**{k:v.to(device) for k,v in x.items()},labels=y.to(device))
            outputs.loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(),1.0)
            opt.step(); sched.step(); losses.append(outputs.loss.item())
            if batch_idx % a.log_every == 0 or batch_idx == len(train_loader):
                completed=epoch*len(train_loader)+batch_idx
                elapsed=time.monotonic()-start
                eta=elapsed/completed*(steps-completed)/60
                print(f'Epoch {epoch+1}/{a.epochs} batch {batch_idx}/{len(train_loader)} loss={np.mean(losses):.4f} estimated remaining training minutes={eta:.1f}', flush=True)
        print(f'Epoch {epoch+1}: evaluating validation split', flush=True)
        val=scores(va.score,predict(va,model)); criterion=val["qwk"] if val["qwk"] is not None else -1.0
        logs.append({"epoch":epoch+1,"training_loss":float(np.mean(losses)),**val})
        print(logs[-1], flush=True)
        if criterion>best:
            best=criterion; model.save_pretrained(ckpt); tokenizer.save_pretrained(ckpt)
    (a.out/"training_history.json").write_text(json.dumps(logs,indent=2,allow_nan=False))
    import transformers
    config={**vars(a),"data":str(a.data),"out":str(a.out),"device":str(device),
            "torch":torch.__version__,"transformers":transformers.__version__,
            "resolved_model_revision":getattr(model.config,"_commit_hash",None)}
    (a.out/"run_config.json").write_text(json.dumps(config,indent=2,default=str))
    # Test set is accessed only after final selection.
    mode=(a.data/"DATA_MODE.txt").read_text().strip()
    selected=AutoModelForSequenceClassification.from_pretrained(ckpt,local_files_only=True).to(device)
    te=pd.read_csv(a.data/"test.csv")
    print("Evaluating selected saved checkpoint on validation and test splits", flush=True)
    for name,df in [("validation",va),("test",te)]:
        report=evaluate(df,predict(df,selected),a.out/name,mode,a.min_group_n)
        print(name,report["overall"])
if __name__=="__main__":main()
