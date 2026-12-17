import argparse
from pathlib import Path
import json
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from aes.metrics import evaluate

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--data",type=Path,required=True); p.add_argument("--out",type=Path,required=True)
    p.add_argument("--min-group-n",type=int,default=30); a=p.parse_args()
    mode=(a.data/"DATA_MODE.txt").read_text().strip()
    tr=pd.read_csv(a.data/"train.csv"); va=pd.read_csv(a.data/"validation.csv"); te=pd.read_csv(a.data/"test.csv")
    # Fixed hyperparameters; no test tuning. Only text features enter the model.
    model=make_pipeline(TfidfVectorizer(ngram_range=(1,2),min_df=2,max_features=50000,sublinear_tf=True),Ridge(alpha=5,solver="lsqr"))
    model.fit(tr.text,tr.score)
    a.out.mkdir(parents=True,exist_ok=True); joblib.dump(model,a.out/"model.joblib")
    for name,df in [("validation",va),("test",te)]:
        r=evaluate(df,model.predict(df.text),a.out/name,mode,a.min_group_n)
        print(name,json.dumps(r["overall"]))
if __name__=="__main__": main()
