"""Read-only V2 checkpoint evaluation; writes aggregate-only reports to a NEW local runs/ directory."""
import argparse
import hashlib
import json
import re
from importlib.metadata import version
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from aes.data import normalize, REQUIRED
from aes.metrics import discretize

MODELS = ("tfidf", "linguistic", "bert")
V2_TEST_SHA = "8f6e0cefe67c47e983ad39610a63c257f4fcd061c4e1f12ec0ee00269345821a"
PRIMARY = ("qwk", "mae", "exact_agreement", "adjacent_agreement", "mean_signed_error")

def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024*1024), b""):
            h.update(block)
    return h.hexdigest()

def fingerprint(df):
    # Identical serialization to V2 aes.metrics.evaluate.
    return hashlib.sha256(df[["essay_id","text","score","prompt","group"]].to_csv(index=False).encode()).hexdigest()

def text_key(text):
    return hashlib.sha256(" ".join(str(text).lower().split()).encode()).hexdigest()

def overlap_check(frames):
    seen_ids, seen_text = set(), set()
    for name, df in frames.items():
        if df.essay_id.astype(str).duplicated().any():
            raise ValueError(f"Duplicate essay ID in {name}")
        ids = set(df.essay_id.astype(str))
        texts = {text_key(t) for t in df.text}
        if ids & seen_ids or texts & seen_text:
            raise ValueError(f"Essay ID or normalized exact-text overlap: {name}; stop, investigate locally")
        seen_ids |= ids
        seen_text |= texts

def read_split(path):
    # Match V2 pandas defaults (fingerprint and ordering).
    df = pd.read_csv(path)
    check_frame(df)
    if "split_group" not in df or df.split_group.isna().any():
        raise ValueError("Missing split_group")
    return df

def check_frame(df):
    if not set(REQUIRED).issubset(df.columns) or df.empty:
        raise ValueError("Missing required fields or empty split")
    if df[["essay_id","text","prompt"]].isna().any().any():
        raise ValueError("Missing essay ID, text or prompt")
    if any(df[c].astype(str).str.strip().eq("").any() for c in ("essay_id","text","prompt")):
        raise ValueError("Blank fields")
    if not pd.to_numeric(df.score, errors="raise").isin(range(1,7)).all():
        raise ValueError("Human scores must be integer rubric levels 1–6")

def external_frame(path):
    raw = pd.read_csv(path, low_memory=False)
    if "competition_set" not in raw or set(raw.competition_set.astype(str).str.strip().str.lower()) != {"test"}:
        raise ValueError("Expected official PERSUADE test release with competition_set=test; verify source")
    mapping = dict(zip(REQUIRED,["essay_id","full_text","holistic_essay_score","prompt_name","ell_status"]))
    df = normalize(raw, mapping)
    check_frame(df)
    return df

_WORD = re.compile(r"\b[\w]+(?:['’-][\w]+)*\b", re.UNICODE)
_CONNECTORS = ("because", "therefore", "however", "although", "moreover", "furthermore", "consequently", "nevertheless", "for example", "in conclusion", "on the other hand")
FEATURE_NAMES = ("log_words","type_token_ratio","mean_word_chars","mean_words_per_sentence",
                 "log_sentences","log_paragraphs","long_word_fraction","punctuation_per_word",
                 "connectors_per_word")
def features(texts):
    rows=[]
    for text in texts:
        t=str(text)
        words=_WORD.findall(t.lower()); n=max(len(words),1)
        sentences=max(sum(bool(_WORD.search(s)) for s in re.split(r"[.!?]+",t)),1)
        paragraphs=max(sum(bool(_WORD.search(s)) for s in re.split(r"\n\s*\n",t)),1)
        connectors=sum(len(re.findall(r"\b"+re.escape(c)+r"\b",t.lower())) for c in _CONNECTORS)
        rows.append([np.log1p(len(words)),len(set(words))/n,sum(map(len,words))/n,
                     len(words)/sentences,np.log1p(sentences),np.log1p(paragraphs),
                     sum(len(w)>=7 for w in words)/n,sum(t.count(c) for c in ",;:!?")/n,connectors/n])
    return np.array(rows, dtype=float)

def fit_linguistic(train):
    # Fixed hyperparameters; text only. No prompt/group demographics or calibration.
    return make_pipeline(StandardScaler(), Ridge(alpha=10, solver="lsqr")).fit(features(train.text),train.score)

class FrozenBert:
    def __init__(self, path, max_length, device, batch_size):
        import torch
        from transformers import AutoTokenizer, AutoModelForSequenceClassification
        self.torch=torch; self.max_length=max_length; self.batch_size=batch_size
        if device == "auto":
            device="cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")
        self.device=torch.device(device)
        self.tokenizer=AutoTokenizer.from_pretrained(path,local_files_only=True)
        self.model=AutoModelForSequenceClassification.from_pretrained(path,local_files_only=True).to(self.device).eval()
        if self.model.config.num_labels!=1:
            raise ValueError("Expected scalar regression head")
    def predict(self, texts):
        preds=[]; lengths=[]
        texts=list(map(str,texts))
        with self.torch.no_grad():
            for i in range(0,len(texts),self.batch_size):
                chunk=texts[i:i+self.batch_size]
                raw=self.tokenizer(chunk,truncation=False,add_special_tokens=True,verbose=False)
                lengths.extend(map(len,raw["input_ids"]))
                inputs=self.tokenizer(chunk,truncation=True,max_length=self.max_length,padding=True,return_tensors="pt")
                logits=self.model(**{k:v.to(self.device) for k,v in inputs.items()}).logits.reshape(-1)
                preds.extend(logits.cpu().tolist())
        return np.asarray(preds), np.asarray(lengths)

def matrix(y,p):
    return np.bincount((np.asarray(y,dtype=int)-1)*6+np.asarray(p,dtype=int)-1,minlength=36).reshape(6,6)

def metrics(cm):
    c=np.asarray(cm,dtype=float); n=c.sum()
    if not n:
        return {k:None for k in PRIMARY}
    error=np.arange(1,7)[None,:]-np.arange(1,7)[:,None]
    expected=np.outer(c.sum(axis=1),c.sum(axis=0))/n
    denom=(expected*error**2).sum()
    return {"qwk":float(1-(c*error**2).sum()/denom) if denom else None,
            "mae":float((c*abs(error)).sum()/n),
            "exact_agreement":float(c.trace()/n),
            "adjacent_agreement":float(c[abs(error)<=1].sum()/n),
            "mean_signed_error":float((c*error).sum()/n)}

def diagnostics(y, raw, pred):
    c=matrix(y,pred); n=int(c.sum())
    errors=pred-y
    corr=float(np.corrcoef(y,pred)[0,1]) if np.std(y)>0 and np.std(pred)>0 else None
    return {"confusion_matrix":c.tolist(),"score_labels":list(range(1,7)),
            "human_distribution":c.sum(axis=1).tolist(),"predicted_distribution":c.sum(axis=0).tolist(),
            "pearson_r_discrete":corr,"under_score_rate":float(np.mean(errors<0)),
            "over_score_rate":float(np.mean(errors>0)),"disagreement_gt_one_rate":float(np.mean(abs(errors)>1)),
            "raw_prediction_outside_scale_rate":float(np.mean((raw<1)|(raw>6))),
            "by_human_score":{str(k):{"n":int(np.sum(y==k)),"signed_error":float(np.mean(errors[y==k])),
                                      "mae":float(np.mean(abs(errors[y==k])))} for k in range(1,7) if np.sum(y==k)>=30}}

def interval(values, requested):
    vals=[v for v in values if v is not None and np.isfinite(v)]
    if len(vals)<max(20, int(.8*requested)):
        return {"lower":None,"upper":None,"valid":len(vals)}
    lo,hi=np.quantile(vals,[.025,.975])
    return {"lower":float(lo),"upper":float(hi),"valid":len(vals)}

def paired_bootstrap(y, preds, clusters, reps, seed, min_clusters=20):
    """Paired cluster resampling, same draw for every model; conditional on fitted models."""
    _, idx=np.unique(np.asarray(clusters).astype(str),return_inverse=True)
    n_clusters=int(idx.max()+1)
    point={name:metrics(matrix(y,p)) for name,p in preds.items()}
    if n_clusters<min_clusters:
        return {"n":len(y),"clusters":n_clusters,"point":point,"status":"insufficient clusters for intervals"}
    cubes={}
    for name,p in preds.items():
        codes=idx*36+(np.asarray(y,dtype=int)-1)*6+np.asarray(p,dtype=int)-1
        cubes[name]=np.bincount(codes,minlength=n_clusters*36).reshape(n_clusters,36)
    rng=np.random.default_rng(seed)
    draws={name:{k:[] for k in PRIMARY} for name in preds}
    diffs={name:{k:[] for k in PRIMARY} for name in preds if name!="tfidf"}
    for _ in range(reps):
        weights=np.bincount(rng.integers(0,n_clusters,size=n_clusters),minlength=n_clusters)
        ms={name:metrics((weights@cube).reshape(6,6)) for name,cube in cubes.items()}
        for name,m in ms.items():
            for k,v in m.items():draws[name][k].append(v)
        for name,delta in diffs.items():
            for k in PRIMARY:
                a,b=ms[name][k],ms["tfidf"][k]
                delta[k].append(a-b if a is not None and b is not None else None)
    return {"n":len(y),"clusters":n_clusters,"point":point,
            "intervals":{name:{k:interval(v,reps) for k,v in cols.items()} for name,cols in draws.items()},
            "difference_vs_tfidf":{name:{k:{"estimate":point[name][k]-point["tfidf"][k] if point[name][k] is not None and point["tfidf"][k] is not None else None,**interval(v,reps)} for k,v in cols.items()} for name,cols in diffs.items()}}

def differential(df,preds,min_cell):
    """Descriptive conditional residual gaps, Yes minus No, equal-weight shared prompt/score cells."""
    d=df.reset_index(drop=True)
    group=d.group.fillna("Unknown").astype(str)
    if not {"Yes","No"}.issubset(set(group)):
        return {"status":"requires Yes and No ELL groups"}
    # A stricter minimum than V2; retain only jointly supported prompt-score cells.
    keys=[]
    for (prompt,score),idx in d.groupby(["prompt","score"]).groups.items():
        ids=np.asarray(list(idx)); a=ids[group.iloc[ids].to_numpy()=="Yes"]; b=ids[group.iloc[ids].to_numpy()=="No"]
        if len(a)>=min_cell and len(b)>=min_cell:keys.append((a,b))
    if not keys:
        return {"status":"no common prompt-score cells meeting threshold","supported_cells":0}
    y=d.score.to_numpy()
    return {"supported_cells":len(keys),"min_cell":min_cell,
            "yes_minus_no_equal_weight_residual_gap":{name:float(np.mean([(p[a]-y[a]).mean()-(p[b]-y[b]).mean() for a,b in keys])) for name,p in preds.items()}}

def report(df, raw_preds, lengths, reps, seed, min_n, min_cell, max_length):
    df=df.reset_index(drop=True); y=df.score.to_numpy(dtype=int)
    preds={k:discretize(v) for k,v in raw_preds.items()}
    if any(len(p)!=len(y) for p in preds.values()):
        raise ValueError("Prediction count mismatch")
    cluster=df.split_group.astype(str).to_numpy()
    result={"evaluation_sha256":fingerprint(df),"overall":paired_bootstrap(y,preds,cluster,reps,seed),
            "score_diagnostics":{k:diagnostics(y,np.asarray(raw_preds[k]),v) for k,v in preds.items()},
            "ell":{},"prompt":{},"word_length":{},"differential_prediction":differential(df,preds,min_cell),
            "truncation":{"max_length":max_length,"n":len(y),"rate":float(np.mean(lengths>max_length))},
            "truncation_strata":{}}
    word_count=df.text.astype(str).str.split().str.len()
    strata={"ell":df.group.fillna("Unknown").astype(str),"prompt":df.prompt.astype(str),
            "word_length":pd.cut(word_count,[-1,149,299,499,np.inf],labels=["0-149","150-299","300-499","500+"]).astype(str),
            "truncation_strata":pd.Series(np.where(lengths>max_length,"truncated","not_truncated"))}
    for name,vec in strata.items():
        for key in sorted(set(vec)):
            mask=(vec==key).to_numpy()
            if mask.sum()<min_n:continue
            py={k:v[mask] for k,v in preds.items()}
            # Bootstrap ELL only; prompt/length/truncation summaries are descriptive.
            result[name][key]=(paired_bootstrap(y[mask],py,cluster[mask],reps,seed) if name=="ell" else
                               {"n":int(mask.sum()),"point":{k:metrics(matrix(y[mask],p)) for k,p in py.items()}})
    return result

def verify_v2(df,preds,baseline_metrics,bert_metrics):
    for name,path in (("tfidf",baseline_metrics),("bert",bert_metrics)):
        ref=json.loads(Path(path).read_text())
        if ref.get("data_mode")!="REAL_USER_SUPPLIED" or ref.get("evaluation_sha256")!=fingerprint(df):
            raise ValueError(f"{name}: V2 test fingerprint or data mode mismatch")
        actual=metrics(matrix(df.score.to_numpy(),discretize(preds[name])))
        for k in PRIMARY:
            v=ref["overall"][k]
            if v is None or actual[k] is None or not np.isclose(v,actual[k],atol=1e-8,rtol=0):
                raise ValueError(f"{name}: frozen checkpoint metric mismatch ({k}); investigate before external evaluation")

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,required=True)
    p.add_argument("--baseline-run",type=Path,required=True)
    p.add_argument("--bert-run",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--external",type=Path,help="Official local PERSUADE test CSV, separate from V2 training release")
    p.add_argument("--bootstrap",type=int,default=1000)
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--min-n",type=int,default=30)
    p.add_argument("--min-cell",type=int,default=10)
    p.add_argument("--batch-size",type=int,help="Defaults to the saved V2 run configuration")
    p.add_argument("--device",choices=["auto","cpu","cuda","mps"],default="auto")
    a=p.parse_args(argv)
    if a.bootstrap<100 or a.min_n<30 or a.min_cell<5 or (a.batch_size is not None and a.batch_size<1):p.error("Invalid thresholds")
    if a.out.exists():p.error("Output exists; choose a new path")
    # Keep default invocation outputs under ignored local runs; no writes to source artifacts.
    if not a.out.resolve().is_relative_to(Path("runs").resolve()):p.error("--out must be under project runs/")
    if (a.data/"DATA_MODE.txt").read_text().strip()!="REAL_USER_SUPPLIED":p.error("V3 real-data evaluation requires V2 real-data artifacts")
    cfg=json.loads((a.bert_run/"run_config.json").read_text())
    max_length=int(cfg["max_length"])
    batch_size=a.batch_size if a.batch_size is not None else int(cfg["batch_size"])
    if batch_size<1:raise ValueError("Invalid saved batch size")
    if not 2<=max_length<=512:raise ValueError("Bad saved max_length")
    frames={k:read_split(a.data/f"{k}.csv") for k in ("train","validation","test")}
    if any(set(frames[x].split_group)&set(frames[y].split_group) for x,y in [("train","test"),("train","validation"),("test","validation")]):
        raise ValueError("V2 split_group overlap")
    overlap_check(frames)
    if fingerprint(frames["test"])!=V2_TEST_SHA:
        raise ValueError("Internal test differs from documented V2 held-out fingerprint; stop and reconcile")
    if a.external:
        frames["external"]=external_frame(a.external)
        overlap_check(frames)
    baseline=joblib.load(a.baseline_run/"model.joblib")  # trusted local artifact only
    linguistic=fit_linguistic(frames["train"])
    bert=FrozenBert(a.bert_run/"model",max_length,a.device,batch_size)
    results={}
    for name in ("test","external"):
        if name not in frames:continue
        df=frames[name]
        b,lengths=bert.predict(df.text)
        preds={"tfidf":baseline.predict(df.text),"linguistic":linguistic.predict(features(df.text)),"bert":b}
        if name=="test":verify_v2(df,preds,a.baseline_run/"test/metrics.json",a.bert_run/"test/metrics.json")
        results[name]=report(df,preds,lengths,a.bootstrap,a.seed,a.min_n,a.min_cell,max_length)
    provenance={"split_file_sha256":{k:sha(a.data/f"{k}.csv") for k in ("train","validation","test")},
                "external_source_sha256":sha(a.external) if a.external else None,
                "baseline_model_sha256":sha(a.baseline_run/"model.joblib"),
                "bert_model_file_sha256":{str(f.relative_to(a.bert_run/"model")):sha(f) for f in sorted((a.bert_run/"model").rglob("*")) if f.is_file()},
                "bert_run_config_sha256":sha(a.bert_run/"run_config.json"),
                "bootstrap":a.bootstrap,"seed":a.seed,"min_n":a.min_n,"min_cell":a.min_cell,
                "max_length":max_length,"batch_size":batch_size,"device":str(bert.device),
                "versions":{name:version(name) for name in ("numpy","pandas","scikit-learn","joblib","torch","transformers")}}
    a.out.mkdir(parents=True,exist_ok=False)
    (a.out/"validation.json").write_text(json.dumps({"status":"DESCRIPTIVE_RESEARCH_ONLY","provenance":provenance,"features":FEATURE_NAMES,"results":results},indent=2,allow_nan=False))
    for name,r in results.items():
        print(name, json.dumps(r["overall"]["point"],allow_nan=False))
    print("Aggregate report saved locally; no checkpoint or source data changed.")

if __name__=="__main__":main()
