"""Versioned real-data ingestion and repeated scaffold partitions."""
import io
import json
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit, StratifiedGroupKFold

from pharma14.data import FEATURES, molecular_features, sha, now, save_json

DATASETS = {
    "dili": ("dili", "classification"),
    "bioavailability": ("bioavailability_ma", "classification"),
    "caco2": ("caco2_wang", "regression"),
    "microsome": ("clearance_microsome_az", "regression"),
}
SEEDS = (42, 43, 44)

def parse(body, task):
    df = pd.read_csv(io.BytesIO(body))
    if list(df.columns) != ["SMILES", "Y"] or df.empty:
        raise ValueError(f"Unexpected schema: {list(df.columns)}")
    df.Y = pd.to_numeric(df.Y, errors="raise")
    if df.SMILES.isna().any() or not np.isfinite(df.Y).all():
        raise ValueError("Missing structure or nonfinite label")
    if task == "classification" and set(df.Y) != {0, 1}:
        raise ValueError("Expected both binary labels")
    return df

def read_url(url):
    with urlopen(Request(url, headers={"User-Agent": "pharma14-v2/0.2"}), timeout=120) as response:
        body = response.read(10_000_001)
    if not body or len(body) > 10_000_000:
        raise ValueError("Empty or oversized response")
    return body

def fetch(dataset, out, local=None):
    out = Path(out)
    if out.exists():
        raise FileExistsError(out)
    name, task = DATASETS[dataset]
    repo = f"scikit-fingerprints/TDC_{name}"
    filename = f"tdc_{name}.csv"
    revision = None
    if local:
        body = Path(local).read_bytes()
        url = f"https://huggingface.co/datasets/{repo}/blob/main/{filename}"
    else:
        revision = json.loads(read_url(f"https://huggingface.co/api/datasets/{repo}"))["sha"]
        if len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
            raise ValueError("Missing immutable source revision")
        url = f"https://huggingface.co/datasets/{repo}/resolve/{revision}/{filename}"
        body = read_url(url)
    df = parse(body, task)
    out.mkdir(parents=True)
    (out / "source.csv").write_bytes(body)
    save_json(out / "manifest.json", {"dataset": dataset, "task": task, "repo": repo,
        "source_url": url, "revision": revision, "method": "user_supplied_unverified_revision" if local else "resolved_mirror",
        "retrieved_at_utc": now(), "n": len(df), "raw_sha256": sha(out / "source.csv"),
        "label_min": float(df.Y.min()), "label_max": float(df.Y.max()),
        "exact_duplicate_rows": int(df.duplicated().sum())})
    print(dataset, "snapshot rows", len(df), flush=True)

def collapse(records, task):
    if records.empty:
        raise ValueError("No valid molecules")
    n = records.groupby("molecule").label.nunique()
    conflicts = set(n[n > 1].index)
    kept = records.copy()
    if task == "classification":
        kept = kept[~kept.molecule.isin(conflicts)]
    else:
        medians = kept.groupby("molecule").label.median()
        kept["label"] = kept.molecule.map(medians)
    kept = kept.drop_duplicates("molecule").sort_values("molecule").reset_index(drop=True)
    return kept, {"different_label_molecules": len(conflicts),
        "different_label_rows": int(records.molecule.isin(conflicts).sum()), "collapsed_or_excluded_rows": len(records)-len(kept),
        "rule": "exclude conflicting class labels" if task == "classification" else "median across canonical molecule records"}

def collect_features(raw, task, chemistry_errors):
    """Exclude only recognized chemistry failures; unexpected errors still stop."""
    rows = []
    reasons = Counter()
    class_counts = Counter()
    for i, (smi, y) in enumerate(zip(raw.SMILES, raw.Y), start=1):
        try:
            result = molecular_features(smi)
        except chemistry_errors as exc:
            result = None
            reason = type(exc).__name__
        else:
            reason = "invalid_or_nonfinite_features"
        if result is None:
            reasons[reason] += 1
            if task == "classification":
                class_counts[str(int(y))] += 1
            print(f"Excluded source row {i}: {reason}", flush=True)
            continue
        key, group, vector = result
        rows.append({"molecule": key, "scaffold": group, "label": float(y), **dict(zip(FEATURES, vector))})
    return rows, {"invalid_by_reason": dict(reasons), "invalid_by_class": dict(class_counts)}

def prepare(snapshot, out):
    from rdkit import rdBase
    from rdkit.Chem.rdchem import MolSanitizeException, KekulizeException
    snapshot, out = Path(snapshot), Path(out)
    if out.exists():
        raise FileExistsError(out)
    m = json.loads((snapshot / "manifest.json").read_text())
    source = snapshot / "source.csv"
    if m["raw_sha256"] != sha(source):
        raise ValueError("Snapshot hash mismatch")
    if DATASETS[m["dataset"]][1] != m["task"]:
        raise ValueError("Task mismatch")
    raw = parse(source.read_bytes(), m["task"])
    if len(raw) != m["n"]:
        raise ValueError("Row count mismatch")
    rows, invalid_audit = collect_features(raw, m["task"], (MolSanitizeException, KekulizeException))
    print("Chemistry exclusion audit:", json.dumps(invalid_audit), flush=True)
    clean, audit = collapse(pd.DataFrame(rows), m["task"])
    for seed in SEEDS:
        split(clean, m["task"], seed)
    out.mkdir(parents=True)
    clean.to_csv(out / "features.csv", index=False)
    save_json(out / "manifest.json", {"source": m, "n": len(clean), "invalid": len(raw)-len(rows),
        "features_sha256": sha(out / "features.csv"), "rdkit": rdBase.rdkitVersion, "features": FEATURES, **invalid_audit, **audit})
    print(m["dataset"], "prepared", len(clean), flush=True)

def split(df, task, seed):
    if df.molecule.duplicated().any():
        raise ValueError("Duplicate molecules")
    df = df.reset_index(drop=True)
    if task == "classification":
        folds = list(StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed).split(df, df.label, df.scaffold))
        test, val = folds[0][1], folds[1][1]
        train = np.setdiff1d(np.arange(len(df)), np.r_[test, val])
    else:
        trainval, test = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=seed).split(df, groups=df.scaffold))
        a,b = next(GroupShuffleSplit(n_splits=1, test_size=.25, random_state=seed+100).split(df.iloc[trainval], groups=df.iloc[trainval].scaffold))
        train, val = trainval[a], trainval[b]
    parts = {k: df.iloc[ix].copy() for k,ix in zip(("train","validation","test"), (train,val,test))}
    seen = set()
    for key, part in parts.items():
        group = set(part.scaffold)
        if not len(part) or seen & group or (task == "classification" and set(part.label) != {0,1}):
            raise ValueError(f"Invalid scaffold partition: seed={seed}, split={key}")
        seen |= group
    return parts

def load(path):
    path = Path(path)
    man = json.loads((path / "manifest.json").read_text())
    f = path / "features.csv"
    if man["features_sha256"] != sha(f) or man["features"] != FEATURES:
        raise ValueError("Feature checksum/schema mismatch")
    df = pd.read_csv(f, keep_default_na=False)
    if len(df) != man["n"] or not np.isfinite(df[FEATURES + ["label"]]).all().all():
        raise ValueError("Invalid features")
    return df, man
