"""Optional Google TimesFM 2.5 adapter. Uses CPU on Mac; real checkpoint test pending."""
import numpy as np
import pandas as pd

class TimesFM:
    def __init__(self, revision=None):
        import timesfm
        from huggingface_hub import model_info
        model_id="google/timesfm-2.5-200m-pytorch"
        revision=revision or model_info(model_id).sha
        if not revision: raise ValueError("Could not resolve revision")
        self.identity={"model_id":model_id,"revision":revision,"device":"auto-native CPU on Mac expected"}
        self.model=timesfm.TimesFM_2p5_200M_torch.from_pretrained(model_id,revision=revision,torch_compile=False)
        self.model.compile(timesfm.ForecastConfig(max_context=512,max_horizon=32,normalize_inputs=True,
                           use_continuous_quantile_head=True,fix_quantile_crossing=True))
    def predict(self,context,horizon):
        groups=list(context.groupby("item_id",sort=True))
        inputs=[g.sort_values("timestamp").target.to_numpy(dtype=np.float32) for _,g in groups]
        _,q=self.model.forecast(horizon=horizon,inputs=inputs)
        q=np.asarray(q)
        if q.shape!=(len(groups),horizon,10): raise ValueError(f"Unexpected TimesFM quantile shape {q.shape}")
        q=np.maximum(q[:,:,[1,5,9]],0)
        if not np.isfinite(q).all() or (q[:,:,0]>q[:,:,1]).any() or (q[:,:,1]>q[:,:,2]).any():
            raise ValueError("Invalid TimesFM intervals")
        output=[]
        for i,(key,g) in enumerate(groups):
            dates=pd.date_range(g.timestamp.max()+pd.Timedelta(days=7),periods=horizon,freq="W-SAT")
            for j,date in enumerate(dates):
                output.append({"item_id":key,"timestamp":date,"q10":q[i,j,0],"q50":q[i,j,1],"q90":q[i,j,2]})
        return pd.DataFrame(output)
