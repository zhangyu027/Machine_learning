# Version 2 — PERSUADE 2.0 real-data experiment

**Status: training corpus acquired, dataset splits audited, real-data TF-IDF baseline evaluated. BERT evaluation pending.** See [real-data baseline results](V2_BASELINE_RESULTS.md). Version 1 verified the synthetic baseline and BERT training workflow. The [synthetic comparison](synthetic_comparison.md) is not real student performance.

## 1. Acquire and document the data

Download the **training release** from the official [PERSUADE 2.0 repository](https://github.com/scrosseye/persuade_corpus_2.0) (CC BY 4.0; see the associated [paper](https://doi.org/10.1016/j.asw.2024.100865)). Keep the authors' published test release unused for this internal experiment. Store the downloaded CSV locally as `data/raw/persuade.csv`. Do not commit the underlying essays, student IDs or demographic records.

```bash
conda activate student_scoring
mkdir -p data/raw runs
python -c "import pandas as pd; print(pd.read_csv('data/raw/persuade.csv', nrows=0).columns.tolist())"
shasum -a 256 data/raw/persuade.csv
python -m pip freeze > runs/environment-v2.txt
```

Record the actual release, date acquired, SHA-256 and attribution. Inspect column names only first; confirm essay identifier, complete text, holistic score, prompt and one documented group field. Verify rubric 1–6 and missingness. Use a stable writer ID only if the actual release supplies one. No demographic inference from text.

## 2. Prepare and audit the internal splits

Replace `ACTUAL_GROUP_COLUMN` with the actual, documented field name. Confirm other fields against the header and adapt mappings as necessary. Keep the protected data local.

```bash
python -m aes.data --input data/raw/persuade.csv --out data/persuade-v2 \
  --id-col essay_id --text-col full_text --score-col holistic_essay_score \
  --prompt-col prompt_name --group-col ACTUAL_GROUP_COLUMN --seed 42
python -m aes.audit --data data/persuade-v2 --source data/raw/persuade.csv \
  --out runs/persuade-v2-audit.json --min-cell 30
```

If a real writer ID exists, add `--writer-col ACTUAL_WRITER_ID` to preparation. The adapter deduplicates essay rows and groups identical normalized text plus available writer IDs. The audit checks essay-ID and split-group disjointness, score coverage, group-score cell support, prompt coverage and local file fingerprints. It cannot establish absence of near-duplicate or unidentified-writer leakage. Review the audit locally before proceeding; do not publish small counts or raw data.

## 3. Freeze the experiment before test evaluation

- Baseline: fixed TF-IDF + Ridge.
- BERT: Google BERT base uncased (pin a resolved Hugging Face model revision), MSE regression, seed 42, three epochs, 512-token limit, batch size 8 or smaller for memory.
- Select the transformer checkpoint by validation QWK only; keep the same prepared partitions for both models.
- Primary outcome: QWK; secondary: MAE, exact/adjacent agreement, signed error and group error rates. Evaluate subgroup score-conditional residuals only on common support.
- Before reporting, assess prompt mix, score distributions, truncation, subgroup sample sizes and missingness. Add clustered bootstrap intervals (using available writer or split group) and prompt-specific checks as a planned extension. Do not claim causal fairness, formal DIF, operational validity or a replicated official benchmark.

```bash
python -m aes.baseline --data data/persuade-v2 --out runs/persuade-v2-baseline
python -m aes.transformer --data data/persuade-v2 --out runs/persuade-v2-bert \
  --model google-bert/bert-base-uncased --revision REPLACE_WITH_VERIFIED_COMMIT_SHA \
  --epochs 3 --batch-size 8 --max-length 512 --seed 42
python -m aes.compare --baseline runs/persuade-v2-baseline/test/metrics.json \
  --transformer runs/persuade-v2-bert/test/metrics.json \
  --out runs/persuade-v2-comparison.md
```

Transformer training now accepts `--device auto|cuda|mps|cpu` and `--log-every`; Apple MPS availability has been confirmed on the user's Mac, but the new MPS training path has not been executed there yet. Run a synthetic MPS smoke test first and estimate runtime from batch progress. A controlled NVIDIA GPU is an alternative. If using hosted compute, ensure the dataset terms and privacy conditions permit transfer and keep access restricted. Use a private local or approved environment for student text.

## 4. Release gates

- [x] Actual training CSV and schema confirmed; source hash and environment recorded.
- [x] Internal splits created and audit passed; all six score levels and 15 prompts present in each partition.
- [x] Real baseline run completed; aggregate results recorded.
- [ ] Real BERT run completed; matching test fingerprints verified.
- [ ] Aggregate results, limitations, privacy review and reproducibility documented.
- [ ] Optional independent official test replication only after internal analysis finalized.

Baseline test results are available; BERT and the real-data comparison remain pending. The audit passed on both synthetic and real data.
