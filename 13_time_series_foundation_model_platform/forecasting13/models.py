"""Fixed baselines and optional local Chronos quantile inference."""
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

QUANTILES=(0.1,0.5,0.9)
MODEL_IDS={"chronos2":"amazon/chronos-2","chronos3":"amazon/chronos-3-tiny"}
LAGS=(1,2,4,8,13)

def baseline(history, horizon, model, season=52):
    y=np.asarray(history,dtype=float)
    if len(y)<season or horizon>season: raise ValueError("Insufficient history or unsupported horizon")
    if model=="naive": return np.repeat(y[-1],horizon)
    if model=="seasonal_naive": return y[-season:][:horizon]
    if model!="ridge": raise ValueError(model)
    out=[]
    for h in range(1,horizon+1):
        # Direct forecast at each horizon, all labels strictly inside history.
        origins=np.arange(max(LAGS),len(y)-h+1)
        X=np.array([[y[i-lag] for lag in LAGS] for i in origins])
        labels=y[origins+h-1]
        fit=make_pipeline(StandardScaler(),Ridge(alpha=10)).fit(X,labels)
        out.append(float(fit.predict(np.array([[y[len(y)-lag] for lag in LAGS]]))[0]))
    return np.maximum(out,0)

def naive_quantiles(history,horizon):
    """Empirical h-step persistence residuals from observed history only."""
    y=np.asarray(history,dtype=float)
    q=np.maximum(np.array([y[-1]+np.quantile(y[h:]-y[:-h],QUANTILES) for h in range(1,horizon+1)]),0)
    q[:,0]=np.minimum(q[:,0],y[-1]);q[:,1]=y[-1];q[:,2]=np.maximum(q[:,2],y[-1])
    return q

class ChronosModel:
    def __init__(self,name,device="cpu",revision=None):
        from chronos import BaseChronosPipeline
        from huggingface_hub import model_info
        model_id=MODEL_IDS[name]
        revision=revision or model_info(model_id).sha
        if not revision: raise ValueError("Could not resolve model revision")
        self.identity={"model_id":model_id,"revision":revision,"device":device}
        self.pipeline=BaseChronosPipeline.from_pretrained(model_id,revision=revision,device_map=device)
    def predict(self,context,horizon):
        # Only past observations, no future covariates or labels.
        result=self.pipeline.predict_df(context[["item_id","timestamp","target"]].copy(),
               prediction_length=horizon,quantile_levels=list(QUANTILES),id_column="item_id",
               timestamp_column="timestamp",target="target")
        if "target_name" in result and set(result.target_name)!={"target"}:
            raise ValueError("Unexpected Chronos target")
        cols={str(c):c for c in result.columns}
        req={"item_id","timestamp","0.1","0.5","0.9"}
        if not req.issubset(cols): raise ValueError(f"Unexpected prediction schema: {list(result.columns)}")
        result=result.rename(columns={cols[str(q)]:f"q{int(q*100):02d}" for q in QUANTILES})
        result=result[["item_id","timestamp","q10","q50","q90"]].copy()
        result.timestamp=pd.to_datetime(result.timestamp)
        if result.duplicated(["item_id","timestamp"]).any(): raise ValueError("Duplicate Chronos predictions")
        result[["q10","q50","q90"]]=result[["q10","q50","q90"]].clip(lower=0)
        if not np.isfinite(result[["q10","q50","q90"]]).all().all() or (result.q10>result.q50).any() or (result.q50>result.q90).any():
            raise ValueError("Invalid or crossing quantiles")
        return result
