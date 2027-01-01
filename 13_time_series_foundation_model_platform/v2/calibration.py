"""Temporal calibration: two disjoint learning stages, then previously seen V1 benchmark."""
import math
import numpy as np
import pandas as pd

def fit_rules(rows, bias_folds=5, interval_folds=5):
    """Fit per model/series: median residual then nonnegative CQR expansion.
    Folds must be chronologically ordered, with one row per horizon and origin.
    """
    if bias_folds < 1 or interval_folds < 1:
        raise ValueError("Both calibration stages must be nonempty")
    bias = rows[rows.fold <= bias_folds]
    cal = rows[rows.fold.between(bias_folds+1, bias_folds+interval_folds)]
    cutoff = bias_folds+interval_folds
    if bias.empty or cal.empty or set(bias.fold)!=set(range(1,bias_folds+1)) or set(cal.fold)!=set(range(bias_folds+1,cutoff+1)):
        raise ValueError("Missing calibration folds")
    if bias.timestamp.max() > cal.origin.min():
        raise ValueError("Bias labels unavailable at interval calibration origin")
    rules = {}
    for (model, item), group in bias.groupby(["model","item_id"]):
        shift = float(np.median(group.target-group.prediction))
        c=cal[(cal.model==model)&(cal.item_id==item)]
        if c.empty: raise ValueError("Missing calibration series")
        if not np.isfinite(shift): raise ValueError("Invalid bias correction")
        expansion=None
        if c[["q10","q90"]].notna().all().all():
            lo=np.maximum(0,c.q10.to_numpy()+shift)
            hi=np.maximum(0,c.q90.to_numpy()+shift)
            scores=np.maximum.reduce([lo-c.target.to_numpy(),c.target.to_numpy()-hi,np.zeros(len(c))])
            n=len(scores); rank=math.ceil((n+1)*.8)
            if rank>n: raise ValueError("Too few interval calibration observations")
            expansion=float(np.sort(scores)[rank-1])
        elif c[["q10","q90"]].notna().any().any():
            raise ValueError("Partial quantiles")
        rules[(model,item)]={"model":model,"item_id":item,"shift":shift,"expansion":expansion,
                            "bias_n":len(group),"interval_n":len(c) if expansion is not None else 0}
    return rules

def apply_rules(rows,rules):
    adjusted=rows.copy()
    for (model,item), group in rows.groupby(["model","item_id"]):
        rule=rules[(model,item)]; ix=group.index
        shift=rule["shift"]; expansion=rule["expansion"]
        adjusted.loc[ix,"prediction"]=np.maximum(0,group.prediction+shift)
        if expansion is not None:
            adjusted.loc[ix,"q10"]=np.maximum(0,group.q10+shift-expansion)
            adjusted.loc[ix,"q90"]=np.maximum(0,group.q90+shift+expansion)
    adjusted["model"]=adjusted.model+"_calibrated"
    return adjusted

def cost_summary(rows):
    """Hypothetical linear costs, no dollars or real capacity quantities."""
    results=[]
    for model,g in rows.groupby("model"):
        for action in ("prediction","q90"):
            if g[action].isna().any(): continue
            err=g[action]-g.target
            for ratio in (2,5):
                cost=np.maximum(err,0)+ratio*np.maximum(-err,0)
                results.append({"model":model,"action":action,"under_over_ratio":ratio,
                                "n":len(g),"mean_cost_units":float(cost.mean())})
    return results
