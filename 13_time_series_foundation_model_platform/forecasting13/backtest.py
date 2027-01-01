"""Shared rolling-origin windows, frozen specifications, paired forecast rows."""
import time
import numpy as np
import pandas as pd
from .models import baseline,naive_quantiles

BASELINES=("naive","seasonal_naive","ridge")

def windows(dates,horizon=4,folds=4,min_history=52):
    dates=pd.DatetimeIndex(dates)
    if not dates.is_unique or not dates.equals(pd.date_range(dates.min(),dates.max(),freq="W-SAT")):
        raise ValueError("Expected ordered contiguous Saturday dates")
    if horizon<1 or horizon>13 or folds<1 or len(dates)<min_history+horizon*folds:
        raise ValueError(f"Need at least {min_history+horizon*folds} common weeks; got {len(dates)}")
    return [(dates[i-1],dates[i:i+horizon]) for i in range(len(dates)-folds*horizon,len(dates),horizon)]

def evaluate(series,horizon=4,folds=4,foundation=None):
    foundation=foundation or {}
    dates=sorted(series.timestamp.unique()); plan=windows(dates,horizon,folds)
    out=[]
    for fold,(origin,future) in enumerate(plan,1):
        context=series[series.timestamp<=origin].copy()
        truth=series[series.timestamp.isin(future)].copy()
        expected=set(zip(truth.item_id,truth.timestamp))
        print(f"Fold {fold}/{len(plan)}: origin {origin.date()}, {len(context)} history rows, {len(truth)} held-out rows",flush=True)
        scales={}
        for key,g in context.groupby("item_id"):
            y=g.sort_values("timestamp").target.to_numpy()
            scales[key]=float(np.mean(np.abs(y[52:]-y[:-52]))) if len(y)>52 else None
            if scales[key]==0: scales[key]=None
            for model in BASELINES:
                start=time.monotonic()
                pred=baseline(y,horizon,model)
                q=naive_quantiles(y,horizon) if model=="naive" else None
                elapsed=time.monotonic()-start
                for h,(date,point) in enumerate(zip(future,pred),1):
                    out.append({"fold":fold,"origin":origin,"timestamp":date,"item_id":key,"horizon":h,"model":model,
                                "prediction":point,"q10":q[h-1,0] if q is not None else np.nan,
                                "q90":q[h-1,2] if q is not None else np.nan,"scale":scales[key],"runtime_seconds":elapsed/horizon})
        for name,model in foundation.items():
            print("  Forecasting with",name,flush=True)
            start=time.monotonic();pred=model.predict(context,horizon);elapsed=time.monotonic()-start
            if set(zip(pred.item_id,pred.timestamp))!=expected or len(pred)!=len(truth):
                raise ValueError(f"{name}: prediction keys differ from planned holdout")
            for row in pred.itertuples(index=False):
                out.append({"fold":fold,"origin":origin,"timestamp":row.timestamp,"item_id":row.item_id,
                            "horizon":list(future).index(row.timestamp)+1,"model":name,"prediction":row.q50,
                            "q10":row.q10,"q90":row.q90,"scale":scales[row.item_id],"runtime_seconds":elapsed/len(pred)})
    result=pd.DataFrame(out).merge(series,on=["item_id","timestamp"],validate="many_to_one")
    if len(result)!=len(out) or not (result.timestamp>result.origin).all(): raise ValueError("Missing/invalid forecast join")
    if not np.isfinite(result[["target","prediction"]]).all().all(): raise ValueError("Nonfinite forecast or truth")
    if result.duplicated(["fold","item_id","timestamp","model"]).any(): raise ValueError("Duplicate forecasts")
    return result

def metrics(df):
    y=df.target.to_numpy();p=df.prediction.to_numpy();e=p-y
    scale=df.scale.to_numpy(dtype=float); valid=np.isfinite(scale)&(scale>0)
    q10=df.q10.to_numpy(dtype=float);q90=df.q90.to_numpy(dtype=float)
    qok=np.isfinite(q10)&np.isfinite(q90)
    def pinball(q,pred):
        err=y[qok]-pred[qok]
        return float(np.mean(np.maximum(q*err,(q-1)*err)))
    return {"n":len(df),"mae":float(np.mean(np.abs(e))),"bias":float(np.mean(e)),
            "mase":float(np.mean(np.abs(e[valid])/scale[valid])) if valid.any() else None,"mase_n":int(valid.sum()),
            "interval_n":int(qok.sum()),
            "coverage_80":float(np.mean((y[qok]>=q10[qok])&(y[qok]<=q90[qok]))) if qok.any() else None,
            "interval_width":float(np.mean(q90[qok]-q10[qok])) if qok.any() else None,
            "mean_pinball_10_50_90":(pinball(.1,q10)+pinball(.5,p)+pinball(.9,q90))/3 if qok.any() else None,
            "forecast_seconds":float(df.runtime_seconds.sum())}

def summarize(result):
    # Micro MAE uses equal row weights, but large-count series can dominate absolute errors.
    overall={k:metrics(g) for k,g in result.groupby("model")}
    by_series=[{"model":m,"item_id":s,**metrics(g)} for (m,s),g in result.groupby(["model","item_id"])]
    by_horizon=[{"model":m,"horizon":int(h),**metrics(g)} for (m,h),g in result.groupby(["model","horizon"])]
    by_fold=[{"model":m,"fold":int(f),**metrics(g)} for (m,f),g in result.groupby(["model","fold"])]
    for m in overall:
        vals=[r["mase"] for r in by_series if r["model"]==m and r["mase"] is not None]
        overall[m]["macro_series_mase"]=float(np.mean(vals)) if vals else None
    return {"overall":overall,"by_series":by_series,"by_horizon":by_horizon,"by_fold":by_fold}
