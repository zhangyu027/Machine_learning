# Documented external-release screening (December 30, 2026)

The original external evaluation failed closed because two normalized essays overlapped the V2 partitions. One matched a training ID (different normalized text), one matched internal-test normalized text (different ID), none matched validation. The screening retained 10,400 of 10,402 distinct external essays; exclusion was based only on ID or normalized exact text, not scores or predictions. This is a screened separate-release subset, not the unmodified official benchmark. Do not overwrite the original or publish the CSV.

From the project root, use the already working Python 3.11 environment (absolute Conda Python path if shell activation is ambiguous). Reproduce the local audit without printing essay text or identifiers:

```bash
python - <<'PY'
from pathlib import Path
import pandas as pd
from v3.validate import external_frame, text_key, overlap_check, sha

source = Path("data/raw/persuade_corpus_2.0_test.csv")
output = Path("data/raw/persuade_corpus_2.0_test_no_overlap.csv")
external = external_frame(source)
frames = {k: pd.read_csv(f"data/persuade-v2/{k}.csv")
          for k in ("train", "validation", "test")}
ids = {str(i) for df in frames.values() for i in df.essay_id}
texts = {text_key(t) for df in frames.values() for t in df.text}
for name, df in frames.items():
    i = external.essay_id.astype(str).isin(set(df.essay_id.astype(str)))
    t = external.text.map(text_key).isin(set(df.text.map(text_key)))
    print(name, "ID", int(i.sum()), "text", int(t.sum()), "either", int((i | t).sum()))
overlap = external.essay_id.astype(str).isin(ids) | external.text.map(text_key).isin(texts)
clean = external.loc[~overlap].copy()
overlap_check({**frames, "external": clean})
if output.exists():
    raise FileExistsError(output)
clean = clean.rename(columns={"text":"full_text", "score":"holistic_essay_score",
                              "prompt":"prompt_name", "group":"ell_status"})
clean["competition_set"] = "test"
clean[["essay_id","full_text","holistic_essay_score","prompt_name",
       "ell_status","competition_set"]].to_csv(output,index=False)
verified = external_frame(output)
overlap_check({**frames, "external": verified})
print("Original",len(external),"Excluded",int(overlap.sum()),"Retained",len(verified))
print("Source SHA256",sha(source),"Derived SHA256",sha(output))
print("Overlap audit: PASSED")
PY
```

Expected counts for the recorded run: 10,402 / 2 / 10,400. Compare SHA-256 with the [empirical report](../reports/V3_PSYCHOMETRIC_RESULTS.md). If counts, hashes or overlap checks differ, investigate instead of forcing a match. If the derived CSV already exists, inspect its hash and retain it; do not recreate blindly. Use an unused output run directory. No known writer IDs or near-duplicate audit were available; exact-text/ID disjointness is not writer independence.
