"""CLI for data retrieval, scaffold-safe feature preparation, and paired benchmark."""
import argparse
import importlib.metadata
from pathlib import Path
import platform
from .data import fetch,prepare,load_features,sha,save_json,now
from .models import baselines,foundation
from .evaluate import evaluate,summarize

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    q=sub.add_parser("fetch");q.add_argument("--out",type=Path,required=True);q.add_argument("--input",type=Path);q.add_argument("--mirror",action="store_true",help="Use pinned scikit-fingerprints TDC CSV mirror")
    q=sub.add_parser("prepare");q.add_argument("--snapshot",type=Path,required=True);q.add_argument("--out",type=Path,required=True)
    q=sub.add_parser("benchmark");q.add_argument("--prepared",type=Path,required=True);q.add_argument("--out",type=Path,required=True)
    q.add_argument("--foundation",nargs="+",choices=["tabpfn2","tabpfn3"],default=[])
    q.add_argument("--tabpfn2-revision");q.add_argument("--tabpfn3-revision");q.add_argument("--accept-research-terms",action="store_true")
    a=p.parse_args(argv)
    if a.cmd=="fetch":return fetch(a.out,a.input,a.mirror)
    if a.cmd=="prepare":return prepare(a.snapshot,a.out)
    if a.out.exists():raise FileExistsError(a.out)
    if len(set(a.foundation))!=len(a.foundation):raise ValueError("Duplicate foundation choices")
    df,m=load_features(a.prepared);models=baselines();identities={}
    for name in a.foundation:
        models[name],identities[name]=foundation(name,getattr(a,name+"_revision"),a.accept_research_terms)
    result,timing=evaluate(df,models);summary=summarize(result)
    a.out.mkdir(parents=True);result.to_csv(a.out/"predictions.csv",index=False)
    versions={}
    for pkg in ("numpy","pandas","scikit-learn","rdkit","tabpfn","torch","huggingface-hub"):
        try:versions[pkg]=importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:pass
    report={"status":"RESEARCH_ONLY_NOT_CLINICAL_VALIDATION","created_at_utc":now(),"prepared":m,
            "prediction_sha256":sha(a.out/"predictions.csv"),"checkpoints":identities,
            "versions":versions,"python":platform.python_version(),"fit_predict_seconds":timing,"metrics":summary}
    save_json(a.out/"metrics.json",report)
    for x in summary["overall"]:
        print(x["model"],x["split"],"AUROC",x["auroc"],"AP",x["average_precision"],"Brier",x["brier"],flush=True)
    print("Saved",a.out/"metrics.json",flush=True)
if __name__=="__main__":main()
