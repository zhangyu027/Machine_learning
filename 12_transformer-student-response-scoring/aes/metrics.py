"""Ordinal agreement and descriptive subgroup diagnostics (not a fairness certification)."""
import json
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score, mean_absolute_error, confusion_matrix

LABELS=[1,2,3,4,5,6]
def discretize(pred):
    pred=np.asarray(pred,dtype=float)
    if not np.isfinite(pred).all(): raise ValueError("Nonfinite predictions")
    return np.clip(np.floor(pred+.5),1,6).astype(int)

def scores(y,pred):
    y=np.asarray(y,dtype=int); p=discretize(pred)
    if not len(y) or len(y)!=len(p) or not np.isin(y,LABELS).all(): raise ValueError("Invalid labels or lengths")
    qwk=cohen_kappa_score(y,p,labels=LABELS,weights="quadratic") if len(np.unique(np.r_[y,p]))>1 else np.nan
    e=p-y
    return {"n":int(len(y)),"qwk":float(qwk) if np.isfinite(qwk) else None,
            "mae":float(mean_absolute_error(y,p)), "exact_agreement":float(np.mean(e==0)),
            "adjacent_agreement":float(np.mean(np.abs(e)<=1)),"mean_signed_error":float(e.mean()),
            "under_score_rate":float(np.mean(e<0)),"over_score_rate":float(np.mean(e>0))}

def fairness(df,pred,min_n=30):
    """Compare subgroup error metrics and within-human-score residual.
    Conditional estimates use only shared score levels with >=5 examples per reported group.
    """
    if min_n < 10: raise ValueError("min_n must be >=10")
    frame=df[["score","group"]].copy(); frame["group"]=frame["group"].fillna("Unknown").astype(str); frame["pred"]=discretize(pred)
    frame["residual"]=frame.pred-frame.score
    eligible = [str(k) for k,v in frame.groupby("group") if len(v)>=min_n]
    common=[]
    if len(eligible)>=2:
        common=[s for s in LABELS if all(len(frame[(frame.group==g)&(frame.score==s)])>=5 for g in eligible)]
    out=[]
    for key,g in frame.groupby("group",dropna=False):
        if len(g)<min_n:
            out.append({"group":str(key),"status":"suppressed (small group)"})
            continue
        m=scores(g.score,g.pred); m.update(group=str(key),status="reported")
        m["score_standardized_signed_error"]=float(g[g.score.isin(common)].groupby("score").residual.mean().mean()) if common else None
        # Relative to all essays, including this group; descriptive only.
        m["mae_minus_overall"]=m["mae"]-scores(frame.score,frame.pred)["mae"]
        out.append(m)
    return {"minimum_group_n":min_n,"common_score_levels":common,"groups":out}

def evaluate(df,pred,out,mode,min_n=30):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    p=discretize(pred)
    fingerprint=hashlib.sha256(df[["essay_id","text","score","prompt","group"]].to_csv(index=False).encode()).hexdigest()
    report={"data_mode":mode,"evaluation_sha256":fingerprint,"overall":scores(df.score,p),
            "confusion_matrix":confusion_matrix(df.score,p,labels=LABELS).tolist(),
            "score_labels":LABELS,"fairness":fairness(df,p,min_n)}
    (out/"metrics.json").write_text(json.dumps(report,indent=2,allow_nan=False))
    return report
