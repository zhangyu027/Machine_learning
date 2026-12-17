"""Prepare essay-level data; never export raw essays in evaluation reports."""
import argparse
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

REQUIRED = ["essay_id", "text", "score", "prompt", "group"]
SCORES = list(range(1, 7))

def synthetic(n=480, seed=42):
    """Artificial rubric-correlated essays, not student work or fairness evidence."""
    rng = np.random.default_rng(seed)
    topics = ["school gardens", "library hours", "cycling paths", "art classes"]
    evidence = ["a survey", "a classroom observation", "a community report", "a local example"]
    rows = []
    for i in range(n):
        score = i % 6 + 1
        prompt = topics[(i // 6) % len(topics)]
        pieces = [f"I think {prompt} matter for students."]
        stages = [
            f"One reason is that {prompt} support learning.",
            f"For example, {rng.choice(evidence)} illustrates this benefit.",
            "This example supports the claim because it connects access to participation.",
            "A different perspective is that the plan might require resources; a smaller pilot could address that concern.",
            "Therefore, the proposal should be evaluated with evidence before expansion."
        ]
        pieces += stages[:score-1]
        # Unique fictional context token for grouping; no personal or protected data.
        pieces.append(f"Fictional scenario {i:04d}.")
        rows.append(dict(essay_id=f"demo-{i:04d}", text=" ".join(pieces), score=score,
                         prompt=prompt, group=rng.choice(["demo-A", "demo-B", "demo-C"])))
    return pd.DataFrame(rows)

def normalize(raw, mapping, writer_col=None):
    if set(mapping) != set(REQUIRED):
        raise ValueError(f"Mapping must contain exactly {REQUIRED}")
    absent = set(mapping.values()) - set(raw.columns)
    if writer_col and writer_col not in raw:
        absent.add(writer_col)
    if absent:
        raise ValueError(f"Missing source columns: {sorted(absent)}")
    df = raw[list(mapping.values())].copy()
    df.columns = list(mapping)
    if writer_col:
        df["writer"] = raw[writer_col]
    # Missing subgroup metadata is retained as Unknown, never inferred.
    df["group"] = df["group"].fillna("Unknown").astype(str).str.strip().replace("", "Unknown")
    for c in ["essay_id", "text", "prompt"]:
        if df[c].isna().any() or df[c].astype(str).str.strip().eq("").any():
            raise ValueError(f"Missing or blank {c}")
        df[c] = df[c].astype(str).str.strip()
    df["score"] = pd.to_numeric(df["score"], errors="raise")
    if not df["score"].isin(SCORES).all():
        raise ValueError("Scores must be integers 1–6; do not silently remap a rubric.")
    df["score"] = df["score"].astype(int)
    # Some corpus releases have multiple discourse-element rows per essay.
    for c in ["text", "score", "prompt", "group"] + (["writer"] if writer_col else []):
        if (df.groupby("essay_id")[c].nunique(dropna=False)>1).any():
            raise ValueError(f"Conflicting {c} values for the same essay_id")
    df = df.drop_duplicates("essay_id").reset_index(drop=True)
    # Union writer and text identity to keep duplicate text and known writers together.
    parent = list(range(len(df)))
    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    seen = {}
    for i, row in df.iterrows():
        keys = [("text", hashlib.sha256(" ".join(row.text.lower().split()).encode()).hexdigest())]
        if writer_col and pd.notna(row.writer) and str(row.writer).strip():
            keys.append(("writer", str(row.writer).strip()))
        for key in keys:
            if key in seen:
                parent[root(i)] = root(seen[key])
            else:
                seen[key] = i
    df["split_group"] = [str(root(i)) for i in range(len(df))]
    return df.drop(columns=["writer"], errors="ignore")

def split(df, seed=42):
    trv, te = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=seed)
                   .split(df, groups=df.split_group))
    tv = df.iloc[trv]
    tr, va = next(GroupShuffleSplit(n_splits=1, test_size=.25, random_state=seed)
                  .split(tv, groups=tv.split_group))
    out = {"train": tv.iloc[tr].copy(), "validation": tv.iloc[va].copy(), "test": df.iloc[te].copy()}
    for name, part in out.items():
        if set(part.score) != set(SCORES):
            raise ValueError(f"{name} lacks a score category; review split and data, don't tune on test.")
    for a,b in [("train","test"),("train","validation"),("validation","test")]:
        assert not set(out[a].split_group) & set(out[b].split_group)
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input", type=Path); p.add_argument("--synthetic", action="store_true")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--id-col", default="essay_id"); p.add_argument("--text-col",default="full_text")
    p.add_argument("--score-col",default="holistic_essay_score")
    p.add_argument("--prompt-col",default="prompt_name")
    p.add_argument("--group-col", help="Explicit demographic or other evaluation column")
    p.add_argument("--writer-col", help="Optional stable writer ID (if available)")
    p.add_argument("--seed",type=int,default=42)
    a=p.parse_args()
    if a.synthetic == bool(a.input): p.error("Choose exactly one of --synthetic or --input")
    if a.synthetic:
        df=normalize(synthetic(seed=a.seed),{k:k for k in REQUIRED})
    else:
        if not a.group_col: p.error("--group-col required for real data; inspect source header")
        raw=pd.read_csv(a.input)
        df=normalize(raw,dict(zip(REQUIRED,[a.id_col,a.text_col,a.score_col,a.prompt_col,a.group_col])),a.writer_col)
    a.out.mkdir(parents=True,exist_ok=True)
    for k,d in split(df,a.seed).items():
        d.to_csv(a.out/f"{k}.csv",index=False)
        print(k,len(d),"score distribution", d.score.value_counts().sort_index().to_dict())
    (a.out/"DATA_MODE.txt").write_text("SYNTHETIC" if a.synthetic else "REAL_USER_SUPPLIED")
if __name__=="__main__": main()
