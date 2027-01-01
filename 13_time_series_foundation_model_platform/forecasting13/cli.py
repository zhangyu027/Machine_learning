"""Run from project directory or via forecast13 console script."""
import argparse
import importlib.metadata
import json
from pathlib import Path
import platform
from .data import snapshot_cdc,snapshot_fda,load_cdc,prepare,save_json,sha,DEFAULT_STATES,TARGETS,now
from .models import ChronosModel
from .backtest import evaluate,summarize,windows

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest="cmd",required=True)
    for name in ("fetch-cdc","fetch-fda"):
        q=sub.add_parser(name);q.add_argument("--out",type=Path,required=True)
    q=sub.add_parser("benchmark")
    q.add_argument("--snapshot",type=Path,required=True);q.add_argument("--out",type=Path,required=True)
    q.add_argument("--states",nargs="+",default=list(DEFAULT_STATES))
    q.add_argument("--targets",nargs="+",choices=list(TARGETS),default=list(TARGETS))
    q.add_argument("--horizon",type=int,default=4);q.add_argument("--folds",type=int,default=4)
    q.add_argument("--foundation",nargs="+",choices=["chronos2","chronos3"],default=[])
    q.add_argument("--device",choices=["cpu","mps","cuda"],default="cpu")
    q.add_argument("--chronos2-revision");q.add_argument("--chronos3-revision")
    a=p.parse_args(argv)
    if a.cmd=="fetch-cdc": return snapshot_cdc(a.out)
    if a.cmd=="fetch-fda": return snapshot_fda(a.out)
    if a.out.exists(): raise FileExistsError(a.out)
    states=tuple(s.upper() for s in a.states)
    if len(states)!=len(set(states)) or len(a.targets)!=len(set(a.targets)) or len(a.foundation)!=len(set(a.foundation)):
        raise ValueError("Duplicate state, target or model")
    raw,manifest=load_cdc(a.snapshot);series,audit=prepare(raw,states,tuple(a.targets))
    print("Series audit:",json.dumps(audit),flush=True)
    windows(sorted(series.timestamp.unique()),a.horizon,a.folds)
    models={}
    for name in a.foundation:
        print("Loading",name,flush=True)
        models[name]=ChronosModel(name,a.device,getattr(a,name+"_revision"))
    result=evaluate(series,a.horizon,a.folds,models)
    summary=summarize(result)
    a.out.mkdir(parents=True,exist_ok=False)
    series.to_csv(a.out/"prepared_series.csv",index=False)
    result.to_csv(a.out/"forecast_rows.csv",index=False)
    versions={}
    for pkg in ("numpy","pandas","scikit-learn","chronos-forecasting","torch","transformers","huggingface-hub"):
        try: versions[pkg]=importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError: pass
    report={"status":"PUBLIC_DATA_RESEARCH_ONLY","created_at_utc":now(),"source":manifest,"series_audit":audit,
            "prepared_sha256":sha(a.out/"prepared_series.csv"),"forecasts_sha256":sha(a.out/"forecast_rows.csv"),
            "settings":{"horizon":a.horizon,"folds":a.folds,"models":list(summary["overall"]),"seasonality":52,
                        "foundation_models":{k:m.identity for k,m in models.items()}},
            "python":platform.python_version(),"versions":versions,"metrics":summary}
    save_json(a.out/"metrics.json",report)
    print(json.dumps(summary["overall"],indent=2,allow_nan=False),flush=True)
    print("Saved",a.out/"metrics.json",flush=True)
if __name__=="__main__":main()
