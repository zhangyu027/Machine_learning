"""Local single-response inference. Research demo only, not a student grading service."""
import argparse,json
from pathlib import Path
from aes.metrics import discretize

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--type",choices=["baseline","transformer"],required=True)
    p.add_argument("--model",type=Path,required=True)
    p.add_argument("--text",required=True)
    p.add_argument("--max-length",type=int,default=512)
    a=p.parse_args()
    if not a.text.strip():p.error("Empty text")
    if a.type=="baseline":
        import joblib
        # Load only a trusted, locally trained artifact.
        v=float(joblib.load(a.model).predict([a.text])[0])
    else:
        import torch
        from transformers import AutoModelForSequenceClassification,AutoTokenizer
        tokenizer=AutoTokenizer.from_pretrained(a.model,local_files_only=True)
        model=AutoModelForSequenceClassification.from_pretrained(a.model,local_files_only=True).eval()
        with torch.no_grad():
            v=float(model(**tokenizer(a.text,return_tensors="pt",truncation=True,max_length=a.max_length)).logits.item())
    print(json.dumps({"research_demo_score":int(discretize([v])[0]),"raw_model_output":v,
                      "warning":"Research prototype; not for real grading or placement."}))
if __name__=="__main__":main()
