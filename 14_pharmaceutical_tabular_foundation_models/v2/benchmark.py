"""Fixed per-endpoint repeated scaffold benchmark; no cross-endpoint pooling."""
import importlib.metadata as md
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (average_precision_score, brier_score_loss, log_loss,
    roc_auc_score, mean_absolute_error, mean_squared_error, r2_score)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from pharma14.data import FEATURES, save_json, sha
from pharma14.models import baselines, foundation
from .data import load, split, SEEDS

def regressors():
    return {"mean": DummyRegressor(), "ridge": make_pipeline(StandardScaler(), Ridge(alpha=10)),
        "random_forest": RandomForestRegressor(n_estimators=300, min_samples_leaf=2, random_state=42, n_jobs=2),
        "hist_gradient_boosting": HistGradientBoostingRegressor(max_iter=150, max_leaf_nodes=15, min_samples_leaf=10, random_state=42)}

def logit(p):
    p = np.clip(p, 1e-6, 1-1e-6)
    return np.log(p/(1-p)).reshape(-1,1)

def conformal_radius(y, p, alpha=.1):
    residuals = np.sort(np.abs(np.asarray(y)-np.asarray(p)))
    k = int(np.ceil((len(residuals)+1)*(1-alpha)))
    if k > len(residuals):
        raise ValueError("Too few calibration rows")
    return float(residuals[k-1])

def classification_metrics(y, p):
    return {"auroc": float(roc_auc_score(y,p)), "ap": float(average_precision_score(y,p)),
        "brier": float(brier_score_loss(y,p)), "log_loss": float(log_loss(y,p,labels=[0,1])),
        "bias": float(np.mean(p-y))}

def regression_metrics(y,p,r):
    return {"mae": float(mean_absolute_error(y,p)), "rmse": float(np.sqrt(mean_squared_error(y,p))),
        "r2": float(r2_score(y,p)), "bias": float(np.mean(p-y)),
        "coverage_90": float(np.mean(np.abs(y-p)<=r)), "interval_width": 2*r}

def checkpoint(task, name, accept):
    if task == "classification":
        revision = "275f19d2add9c2c0de38f9ebaded3856599fa2e7" if name == "tabpfn2" else None
        return foundation(name, revision, accept)
    if name != "tabpfn2":
        raise ValueError("V3 regression not configured")
    from huggingface_hub import hf_hub_download
    from tabpfn import TabPFNRegressor
    repo, file = "Prior-Labs/TabPFN-v2-reg", "tabpfn-v2-regressor-v2_default.ckpt"
    rev = "4972a65a1b30806315c6f92499959ffbfc69a673"
    path = Path(hf_hub_download(repo_id=repo, filename=file, revision=rev))
    return TabPFNRegressor(model_path=path, device="cpu", n_estimators=4, random_state=42), {
        "repo":repo,"file":file,"revision":rev,"sha256":sha(path),"device":"cpu","n_estimators":4}

def group_bootstrap(y, p, groups, task, seed, n=200):
    """Percentile interval conditional on a fitted model; resample test scaffolds."""
    y,p,groups = np.asarray(y),np.asarray(p),np.asarray(groups)
    rng = np.random.default_rng(seed)
    unique = np.unique(groups)
    indices = [np.flatnonzero(groups == g) for g in unique]
    vals = []
    for _ in range(n):
        ix = np.concatenate([indices[i] for i in rng.integers(len(indices), size=len(indices))])
        if task == "classification":
            if len(np.unique(y[ix])) < 2:
                continue
            vals.append(roc_auc_score(y[ix],p[ix]))
        else:
            vals.append(mean_absolute_error(y[ix],p[ix]))
    return {"metric":"auroc" if task=="classification" else "mae", "valid_resamples":len(vals),
        "n_scaffolds":len(unique), "ci95":np.quantile(vals,[.025,.975]).tolist() if len(vals)>=100 else None}

def run(prepared, out, foundation_name=None, accept=False):
    out = Path(out)
    if out.exists():
        raise FileExistsError(out)
    df, man = load(prepared)
    task, dataset = man["source"]["task"], man["source"]["dataset"]
    if foundation_name == "tabpfn3" and (task != "classification" or not accept):
        raise ValueError("TabPFN-3 is classification-only here; explicitly accept personal noncommercial research terms")
    results, predictions, partitions, checkpoints = [], [], [], {}
    for seed in SEEDS:
        parts = split(df,task,seed)
        train,val,test = [parts[k] for k in ("train","validation","test")]
        # Shared deterministic training cap for all model families, fixed before scores.
        train = train.sample(n=min(900,len(train)), random_state=seed).sort_index()
        if task == "classification" and set(train.label) != {0,1}:
            raise ValueError("Training cap eliminated a class")
        for key, part in parts.items():
            for row in part.itertuples():
                partitions.append({"seed":seed,"split":key,"molecule":row.molecule,"scaffold":row.scaffold,
                    "used_for_fit":bool(key=="train" and row.Index in train.index)})
        models = baselines() if task=="classification" else regressors()
        if foundation_name:
            models[foundation_name], identity = checkpoint(task, foundation_name, accept)
            if foundation_name in checkpoints and checkpoints[foundation_name] != identity:
                raise ValueError("Checkpoint changed between splits")
            checkpoints[foundation_name] = identity
        for name, model in models.items():
            print(dataset, "seed", seed, "fit", name, flush=True)
            model.fit(train[FEATURES],train.label)
            y = test.label.to_numpy()
            if task == "classification":
                pv = model.predict_proba(val[FEATURES])[:,1]
                p = model.predict_proba(test[FEATURES])[:,1]
                calibrator = LogisticRegression(C=1,random_state=42).fit(logit(pv),val.label)
                calibrated = calibrator.predict_proba(logit(p))[:,1]
                metrics = {"raw":classification_metrics(y,p),"calibrated":classification_metrics(y,calibrated)}
                extra = {"calibrated_prediction":calibrated}
            else:
                pv = model.predict(val[FEATURES])
                p = model.predict(test[FEATURES])
                radius = conformal_radius(val.label,pv)
                metrics = {"raw":regression_metrics(y,p,radius)}
                extra = {"lower90":p-radius,"upper90":p+radius}
            if not np.isfinite(p).all():
                raise ValueError("Nonfinite prediction")
            boot = group_bootstrap(y,p,test.scaffold,task,seed)
            results.append({"seed":seed,"model":name,"train_n":len(train),"validation_n":len(val),"test_n":len(test),
                "test_scaffolds":test.scaffold.nunique(),"metrics":metrics,"raw_cluster_bootstrap":boot})
            predictions.append(pd.DataFrame({"seed":seed,"model":name,"molecule":test.molecule.to_numpy(),
                "scaffold":test.scaffold.to_numpy(),"label":y,"prediction":p,**extra}))
    out.mkdir(parents=True)
    pd.concat(predictions,ignore_index=True).to_csv(out/"predictions.csv",index=False)
    pd.DataFrame(partitions).to_csv(out/"partitions.csv",index=False)
    summary = {}
    for name in sorted({r["model"] for r in results}):
        rows = [r for r in results if r["model"]==name]
        summary[name] = {kind:{metric:{"mean":float(np.mean(v)),"sd":float(np.std(v,ddof=1))}
            for metric in rows[0]["metrics"][kind] for v in [[r["metrics"][kind][metric] for r in rows]]}
            for kind in rows[0]["metrics"]}
    versions = {}
    for package in ("numpy","pandas","scikit-learn","rdkit","tabpfn","torch","huggingface-hub"):
        try: versions[package] = md.version(package)
        except md.PackageNotFoundError: pass
    report = {"dataset":dataset,"task":task,"prepared":man,"seeds":list(SEEDS),"train_cap":900,
        "checkpoints":checkpoints,"versions":versions,"summary":summary,"per_repeat":results,
        "predictions_sha256":sha(out/"predictions.csv"),"partitions_sha256":sha(out/"partitions.csv")}
    save_json(out/"metrics.json",report)
    print(json.dumps(summary,indent=2),flush=True)
