"""Fine-tune a pretrained encoder for ordinal-score regression; choose checkpoint on validation only."""
import argparse, json, random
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
    a=p.parse_args()
    if a.epochs<1 or a.batch_size<1 or not 2<=a.max_length<=512: p.error("Invalid training parameters")
    set_seed(a.seed); torch.manual_seed(a.seed)
    device=torch.device("cuda" if torch.cuda.is_available() else "cpu")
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
    for epoch in range(a.epochs):
        model.train(); losses=[]
        for x,y in train_loader:
            opt.zero_grad()
            outputs=model(**{k:v.to(device) for k,v in x.items()},labels=y.to(device))
            outputs.loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(),1.0)
            opt.step(); sched.step(); losses.append(outputs.loss.item())
        val=scores(va.score,predict(va,model)); criterion=val["qwk"] if val["qwk"] is not None else -1.0
        logs.append({"epoch":epoch+1,"training_loss":float(np.mean(losses)),**val})
        print(logs[-1])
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
    for name,df in [("validation",va),("test",te)]:
        report=evaluate(df,predict(df,selected),a.out/name,mode,a.min_group_n)
        print(name,report["overall"])
if __name__=="__main__":main()
