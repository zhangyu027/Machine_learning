"""Independently recalculate predictions/interval diagnostics from local artifacts."""
import json
import math
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from pharma14.data import sha
from .data import audit_split
from .benchmark import MIN_SUBSET,CAP

def values(y,p,l,u):
    return {"mae":mean_absolute_error(y,p),"rmse":math.sqrt(mean_squared_error(y,p)),"r2":r2_score(y,p),
        "bias":float(np.mean(p-y)),"coverage_90":float(np.mean((y>=l)&(y<=u))),
        "interval_width":float(np.mean(u-l))}

def verify(path):
    path=Path(path);m=json.loads((path/"metrics.json").read_text())
    for f,key in [("partitions.csv","partitions_sha256"),("predictions.csv","predictions_sha256")]:
        if sha(path/f)!=m[key]:raise ValueError(f"Checksum mismatch: {f}")
    a=pd.read_csv(path/"partitions.csv",keep_default_na=False)
    p=pd.read_csv(path/"predictions.csv",keep_default_na=False)
    audit=audit_split(a)
    if audit!=m["prepared"]["split"]:raise ValueError("Partition audit mismatch")
    if a.used_for_fit.sum()!=m["train_used"] or m["train_used"]!=min(CAP,int((a.split=="train").sum())) or (a.loc[a.used_for_fit,"split"]!="train").any():
        raise ValueError("Train cap/partition mismatch")
    if p.duplicated(["model","split","molecule"]).any() or set(p.model)!=set(m["models"]) or set(p.split)!={"validation","test"}:
        raise ValueError("Unexpected prediction keys")
    if not np.isfinite(p[["label","prediction","lower90","upper90"]]).all().all():raise ValueError("Nonfinite predictions")
    known=set(a.loc[a.split!="test","scaffold"])
    max_delta=0.
    for model,results in m["models"].items():
        rows={}
        for split in ("validation","test"):
            g=p[(p.model==model)&(p.split==split)].set_index("molecule").sort_index()
            ref=a[a.split==split].set_index("molecule").sort_index()
            if not g.index.equals(ref.index) or not g.scaffold.equals(ref.scaffold) or not np.allclose(g.label,ref.label,rtol=0,atol=1e-10):
                raise ValueError("Prediction membership/labels mismatch")
            rows[split]=g
        val,test=rows["validation"],rows["test"]
        r=np.sort(np.abs(val.label-val.prediction))
        k=math.ceil((len(r)+1)*.9)
        radius=float(r[k-1])
        if not math.isclose(radius,results["calibration_radius"],rel_tol=1e-10,abs_tol=1e-10):
            raise ValueError("Calibration radius mismatch")
        for g in rows.values():
            if not np.allclose(g.lower90,g.prediction-radius,rtol=0,atol=1e-10) or not np.allclose(g.upper90,g.prediction+radius,rtol=0,atol=1e-10):
                raise ValueError("Interval endpoint mismatch")
        novel=~test.scaffold.isin(known)
        for key,g in [("test",test),("novel_scaffold",test[novel]),("seen_scaffold",test[~novel])]:
            reported=results[key]
            if key!="test":
                if reported["n"]!=len(g):raise ValueError("Subgroup size mismatch")
                if len(g)<MIN_SUBSET:
                    if reported["status"]!="suppressed_small_n":raise ValueError("Wrong subgroup suppression")
                    continue
            computed=values(g.label,g.prediction,g.lower90,g.upper90)
            for metric,value in computed.items():
                delta=abs(value-reported[metric]);max_delta=max(max_delta,delta)
                if not math.isclose(value,reported[metric],rel_tol=1e-9,abs_tol=1e-9):raise ValueError(f"Metric mismatch: {model}/{key}/{metric}")
    print(json.dumps({"status":"PASSED","models":len(m["models"]),"prediction_rows":len(p),"partition_rows":len(a),
        "max_metric_absolute_delta":max_delta,"partition_audit":audit},indent=2))
