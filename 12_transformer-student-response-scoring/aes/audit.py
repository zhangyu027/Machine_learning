"""Local audit of prepared experiment splits; no essay text or student identifiers are exported."""
import argparse
import hashlib
import json
from pathlib import Path
import pandas as pd

def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--source", type=Path, help="Original local CSV; hash only")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--min-cell", type=int, default=30)
    a = p.parse_args()
    if a.min_cell < 5:
        p.error("--min-cell must be at least 5")
    mode = (a.data / "DATA_MODE.txt").read_text().strip()
    report = {"data_mode": mode, "source_sha256": sha256(a.source) if a.source else None,
              "minimum_cell": a.min_cell, "splits": {}}
    group_sets = {}
    id_sets = {}
    for name in ("train", "validation", "test"):
        path = a.data / f"{name}.csv"
        df = pd.read_csv(path, dtype={"essay_id": str, "split_group": str})
        if df.essay_id.duplicated().any():
            raise ValueError(f"Duplicate essay ID in {name}")
        if set(df.score) != set(range(1, 7)):
            raise ValueError(f"Missing score level in {name}")
        if df.split_group.isna().any():
            raise ValueError(f"Missing split group in {name}")
        group_sets[name] = set(df.split_group)
        id_sets[name] = set(df.essay_id)
        counts = df.groupby(["group", "score"], dropna=False).size()
        eligible = counts[counts >= a.min_cell]
        report["splits"][name] = {
            "rows": len(df), "file_sha256": sha256(path),
            "score_counts": {str(k): int(v) for k,v in df.score.value_counts().sort_index().items()},
            "group_score_cells_at_or_above_threshold": int(len(eligible)),
            "group_score_cells_below_threshold": int(len(counts) - len(eligible)),
            "prompt_count": int(df.prompt.nunique()),
            "unknown_group_count_local_only": int((df.group.fillna("Unknown") == "Unknown").sum()),
            "median_word_count": float(df.text.str.split().str.len().median())
        }
    for x,y in (("train","validation"),("train","test"),("validation","test")):
        if group_sets[x] & group_sets[y] or id_sets[x] & id_sets[y]:
            raise ValueError(f"Split leakage: {x} / {y}")
    report["split_leakage_check"] = "PASS: essay IDs and prepared split groups do not overlap"
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(report, indent=2))
    print(f"Audit written locally: {a.out}; split leakage check passed.")
if __name__ == "__main__":
    main()
