"""Fixed V2 retrospective development study on the original V1 CDC snapshot."""
import argparse
import importlib.metadata
import platform
from pathlib import Path
import pandas as pd
from forecasting13.data import load_cdc,prepare,save_json,sha,now
from forecasting13.models import ChronosModel
from forecasting13.backtest import evaluate,summarize,metrics
from .calibration import fit_rules,apply_rules,cost_summary

SOURCE_HASH="5a1c6a1b8a3b5faf33ffd9afcbdafb0c7ef7fc3f4d78152cb256fdead476ef1f"
PANEL_HASH="4cdcbd3a67bfc15e5a1666c41ee9204d3f2ab2e8dc22c2318e41063644794ff9"
REVISIONS={"chronos2":"915ec4364a8c2ad819c5cbfaf17fb092943969b0","chronos3":"54f1ce6f9b179e4d276c025ba91ccb17c93df235"}

def analyze(rows,series):
    rules=fit_rules(rows,5,5)
    cal=rows[rows.fold<=10]; hold=rows[rows.fold>10].copy()
    if hold.empty or cal.timestamp.max()>hold.origin.min():
        raise ValueError("Calibration and benchmark overlap")
    combined=pd.concat([hold,apply_rules(hold,rules)],ignore_index=True)
    # Outcomes define diagnostic strata only; threshold derived strictly from pre-benchmark history.
    threshold=series[series.timestamp<=hold.origin.min()].groupby("item_id").target.quantile(.75)
    combined["surge"]=combined.target>combined.item_id.map(threshold)
    stress=[{"model":m,"surge":bool(s),**metrics(g)} for (m,s),g in combined.groupby(["model","surge"])]
    return combined,{"summary":summarize(combined),"stress":stress,"illustrative_costs":cost_summary(combined),
                     "surge_thresholds":{k:float(v) for k,v in threshold.items()},
                     "rules":list(rules.values())}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--foundation",nargs="+",choices=["chronos2","chronos3","timesfm"],default=[])
    parser.add_argument("--timesfm-revision")
    a=parser.parse_args(argv)
    if a.out.exists(): raise FileExistsError(a.out)
    if len(set(a.foundation))!=len(a.foundation): raise ValueError("Duplicate foundation model")
    raw,manifest=load_cdc(a.snapshot)
    if manifest["raw_sha256"]!=SOURCE_HASH: raise ValueError("Use original V1 snapshot, not refreshed CDC data")
    series,audit=prepare(raw)
    if len(series)!=1332 or audit["start"]!="2024-11-09" or audit["end"]!="2026-12-19":
        raise ValueError("Unexpected panel")
    # Match exact original contents, independent of output path.
    import hashlib
    if hashlib.sha256(series.to_csv(index=False).encode()).hexdigest()!=PANEL_HASH:
        raise ValueError("Prepared series fingerprint mismatch")
    models={}
    for name in a.foundation:
        print("Loading",name,flush=True)
        if name=="timesfm":
            from .timesfm_adapter import TimesFM
            models[name]=TimesFM(a.timesfm_revision)
        else:
            models[name]=ChronosModel(name,"cpu",REVISIONS[name])
    rows=evaluate(series,4,14,models)
    combined,report=analyze(rows,series)
    a.out.mkdir(parents=True)
    rows.to_csv(a.out/"all_forecasts.csv",index=False)
    combined.to_csv(a.out/"benchmark_forecasts.csv",index=False)
    versions={}
    for pkg in ("numpy","pandas","scikit-learn","torch","chronos-forecasting","timesfm","huggingface-hub","transformers"):
        try: versions[pkg]=importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError: pass
    report.update({"status":"RETROSPECTIVE_DEVELOPMENT_NOT_INDEPENDENT_CONFIRMATION","source":manifest,"series_audit":audit,
                   "prepared_sha256":PANEL_HASH,"all_forecasts_sha256":sha(a.out/"all_forecasts.csv"),
                   "benchmark_sha256":sha(a.out/"benchmark_forecasts.csv"),"created_at_utc":now(),
                   "bias_folds":5,"interval_folds":5,"benchmark_folds":4,"horizon":4,
                   "foundation_models":{k:v.identity for k,v in models.items()},"python":platform.python_version(),"versions":versions})
    save_json(a.out/"metrics.json",report)
    for k,v in report["summary"]["overall"].items():
        print(k,{m:round(v[m],4) if v[m] is not None else None for m in ("mae","mase","bias","coverage_80","interval_width")},flush=True)
    print("Saved",a.out/"metrics.json",flush=True)
if __name__=="__main__": main()
