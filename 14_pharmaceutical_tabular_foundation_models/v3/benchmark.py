"""Temporal, assay/document-separated regression; strict novel-scaffold test subset."""
import importlib.metadata as md
import json
from pathlib import Path

import numpy as np
import pandas as pd
from pharma14.data import FEATURES, save_json, sha
from v2.benchmark import regressors, checkpoint, conformal_radius, regression_metrics, group_bootstrap
from .data import load

SEED=42
CAP=900
MIN_SUBSET=30

def run(prepared,out,foundation=False):
    out=Path(out)
    if out.exists(): raise FileExistsError(out)
    df,manifest=load(prepared)
    full_train=df[df.split=="train"]
    train=full_train.sample(n=min(CAP,len(full_train)),random_state=SEED).sort_index()
    val=df[df.split=="validation"]; test=df[df.split=="test"]
    known_scaffolds=set(df[df.split!="test"].scaffold)
    models=regressors(); identities={}
    if foundation:
        models["tabpfn2"],identities["tabpfn2"]=checkpoint("regression","tabpfn2",False)
    partition=df[["molecule","scaffold","split","year_min","year_max","assays","documents","source_molecules","n_measurements","label"]].copy()
    partition["used_for_fit"]=partition.index.isin(train.index)
    partition["novel_scaffold_test"]=(partition.split=="test")&~partition.scaffold.isin(known_scaffolds)
    results={}; predictions=[]
    for name,model in models.items():
        print(f"Fit {name}: train {len(train)}, validation {len(val)}, test {len(test)}",flush=True)
        model.fit(train[FEATURES],train.label)
        pv=np.asarray(model.predict(val[FEATURES]),dtype=float)
        pt=np.asarray(model.predict(test[FEATURES]),dtype=float)
        if not np.isfinite(pv).all() or not np.isfinite(pt).all(): raise ValueError("Nonfinite prediction")
        radius=conformal_radius(val.label,pv)
        y=test.label.to_numpy()
        novel=~test.scaffold.isin(known_scaffolds).to_numpy()
        record={"calibration_radius":radius,"test":regression_metrics(y,pt,radius),
            "test_cluster_bootstrap":group_bootstrap(y,pt,test.scaffold,"regression",SEED)}
        # Same fitted model and validation interval; report strict novel scaffold subset.
        for group,mask in [("novel_scaffold",novel),("seen_scaffold",~novel)]:
            n=int(mask.sum()); score={"n":n,"status":"reported" if n>=MIN_SUBSET else "suppressed_small_n"}
            if n>=MIN_SUBSET:
                score.update(regression_metrics(y[mask],pt[mask],radius))
                score["cluster_bootstrap"]=group_bootstrap(y[mask],pt[mask],test.scaffold.to_numpy()[mask],"regression",SEED)
            record[group]=score
        results[name]=record
        for split,g,pred in [("validation",val,pv),("test",test,pt)]:
            predictions.append(pd.DataFrame({"model":name,"split":split,"molecule":g.molecule.to_numpy(),
                "scaffold":g.scaffold.to_numpy(),"label":g.label.to_numpy(),"prediction":pred,
                "lower90":pred-radius,"upper90":pred+radius}))
    out.mkdir(parents=True)
    partition.to_csv(out/"partitions.csv",index=False)
    pd.concat(predictions,ignore_index=True).to_csv(out/"predictions.csv",index=False)
    versions={}
    for package in ("numpy","pandas","scikit-learn","rdkit","torch","tabpfn","huggingface-hub"):
        try: versions[package]=md.version(package)
        except md.PackageNotFoundError: pass
    save_json(out/"metrics.json",{"prepared":manifest,"train_cap":CAP,"train_used":len(train),"seed":SEED,
        "validation_n":len(val),"test_n":len(test),"checkpoints":identities,"versions":versions,
        "models":results,"partitions_sha256":sha(out/"partitions.csv"),"predictions_sha256":sha(out/"predictions.csv")})
    print(json.dumps(results,indent=2),flush=True)
