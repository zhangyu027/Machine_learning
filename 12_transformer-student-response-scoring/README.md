# Transformer-Based Automated Student Response Scoring and Fairness Evaluation

**Research portfolio starter • Status: synthetic baseline tested; real-data and transformer experiments pending**

An educational measurement research prototype comparing a conventional NLP baseline with a fine-tuned BERT encoder for predicting holistic writing scores (1–6). The central research question is whether a transformer can improve held-out human–machine agreement while maintaining acceptable error patterns across student subgroups.

This repository is an AI-assisted starter for independent review, execution and extension. Do not present it as a completed experiment, independently authored work, or a validated scoring system. No CDE, clinical, or other confidential records are used.

## Research questions

1. Does BERT outperform TF-IDF + Ridge on quadratic weighted kappa (QWK) and mean absolute error (MAE)?
2. How do agreement and signed scoring errors vary across student groups?
3. Do differences persist when comparing errors at shared human-score levels? What is the role of prompt, score distribution and sample size?

## Design

```mermaid
flowchart TD
 A[Essay text + human score + subgroup metadata] --> B[Validate and deduplicate]
 B --> C[Group-aware train / validation / test split]
 C --> D[TF-IDF + Ridge]
 C --> E[BERT regression via PyTorch]
 D --> F[Held-out agreement and subgroup analysis]
 E --> F
 F --> G[Aggregate metrics and local inference]
```

- **Baseline:** sparse word unigrams/bigrams and Ridge regression.
- **Transformer:** pretrained BERT encoder with a one-output regression head, MSE loss, AdamW, linear warmup/decay, gradient clipping. Save the highest validation QWK checkpoint. No test-set checkpoint selection.
- **Scoring:** raw predictions rounded to nearest integer (half up) and clipped to 1–6; identical scoring rule for both models.
- **Ethics:** group and human-score metadata are used only for labels/evaluation, never as inference-time demographic features. Text can still encode proxies. Do not infer protected attributes from text. Model predictions are research outputs, not real grades.

## Quick start (synthetic end-to-end demonstration)

Python 3.10–3.12; Python 3.11 is recommended. From this repository:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
python -m aes.data --synthetic --out data/demo
python -m aes.baseline --data data/demo --out runs/demo-baseline
python -m aes.predict --type baseline --model runs/demo-baseline/model.joblib --text "A fictional response about school gardens."
```

On Windows activate with `.venv\Scripts\activate`. Outputs are local and ignored by Git. The generated 480 essays are artificial and intentionally have rubric-correlated text patterns. Their apparent agreement is **not** evidence of accuracy on real essays, model fairness, human-rater agreement, or generalization.

## Real dataset: PERSUADE 2.0

Use the official [PERSUADE 2.0 repository](https://github.com/scrosseye/persuade_corpus_2.0) to download the corpus under CC BY 4.0. The authors provide essays and human-assigned holistic scores alongside writer characteristics. Read the [research article](https://doi.org/10.1016/j.asw.2024.100865) and dataset documentation before interpreting demographic fields. Use the official training release for an internal held-out experiment; leave the published test release untouched for potential future replication.

Do not commit essays, raw demographic metadata, per-student data, or model files. Store the CSV locally in `data/raw/`. Inspect the header first because column names can differ across releases:

```bash
python -c "import pandas as pd; print(pd.read_csv('data/raw/persuade.csv', nrows=0).columns.tolist())"
```

Then specify the exact subgroup column name from your release (for example a documented demographic or grade-level field). Use `--writer-col` only if a real stable writer ID is available. Change other names if needed:

```bash
python -m aes.data --input data/raw/persuade.csv --out data/persuade \
  --id-col essay_id --text-col full_text --score-col holistic_essay_score \
  --prompt-col prompt_name --group-col REPLACE_WITH_ACTUAL_COLUMN
```

The adapter validates the 1–6 rubric, rejects conflicting essay-level labels/metadata, collapses discourse-element duplicates, and groups identical normalized text plus known writer identities before splitting. The train/validation/test target proportions are 60/20/20 by groups, not exact row counts. Inspect partition distributions before training. Random within-corpus evaluation does not establish generalization to unseen prompts, ages, schools, or tests. If writer identifiers are absent, writer-level leakage cannot be ruled out. Avoid reporting the published benchmark as replicated: these are internal splits.

## Train and compare

```bash
python -m pip install -e '.[transformer]'
python -m aes.baseline --data data/persuade --out runs/baseline
python -m aes.transformer --data data/persuade --out runs/bert \
  --model google-bert/bert-base-uncased --epochs 3 --batch-size 8 --max-length 512
python -m aes.compare --baseline runs/baseline/test/metrics.json \
  --transformer runs/bert/test/metrics.json --out reports/real_comparison.md
```

A GPU is recommended; use a smaller batch for limited memory. The transformer must download model files on its first run. For a reproducible experiment, pin the upstream Hugging Face revision with `--revision COMMIT_HASH` (not the default moving main branch), record package versions (`pip freeze > runs/environment.txt`), record the exact dataset release and file SHA-256, and retain the split manifest locally. The model is not guaranteed bitwise deterministic on GPU. Record the fraction of essays truncated at 512 tokens and evaluate length-dependent error; a longer or chunked encoder is a future comparison.

Both models must use the identical prepared split directory. Evaluate test only after model selection. Do not tune using the test report. To inspect multiple demographic fields, plan the fields ahead of time, keep the same split and scores, and avoid selective reporting.

## Evaluation

| Metric | Interpretation |
|---|---|
| QWK | Chance-adjusted agreement with squared ordinal disagreement weights, fixed six categories; higher is better. Undefined for a constant identical label/prediction set. |
| MAE | Average absolute error in rubric points; lower is better. |
| Exact / adjacent agreement | Fraction of predictions equal to / within one point of the human score. |
| Signed error | Mean predicted minus human score; negative indicates under-scoring. |
| Under-/over-scoring | Fraction of predictions below/above human scores. |
| Score-standardized signed error | Equal-weight within-human-score residual for score levels supported by every reported subgroup (at least five observations per cell); reduces confounding from differing score distributions, but does not establish causal fairness. |

Small groups (default N<30) are suppressed in aggregate reports; increase this threshold for actual disclosure review. Reports include a fixed-label confusion matrix and group metrics. Small groups' labels are still visible in local reports: do not publish them without privacy review. Human-assigned scores are reference labels, not infallible truth. Subgroup agreement depends on score distributions, prompt mix, missing demographic data, label reliability, and sampling; compare residuals and MAE alongside QWK. A zero mean signed error can mask large opposite-direction errors. No inference of statistical significance, formal DIF, or fairness certification is made. Add confidence intervals with appropriate clustered bootstrap, prompt-conditional analyses, and rater-reliability evidence before any consequential use.

## Local inference / deployable container

```bash
python -m aes.predict --type transformer --model runs/bert/model \
  --max-length 512 --text "A fictional response written solely for the demonstration."
# Baseline container (trusted artifacts only)
docker build -t essay-scoring-demo .
docker run --rm -v "$PWD/runs/baseline:/model:ro" essay-scoring-demo \
  --type baseline --model /model/model.joblib --text "A fictional response."
```

Dockerfile packages the baseline inference CLI, not a hosted production API or transformer GPU service. Use the same max length as training. Never load untrusted joblib files. Human review is required for any real scoring use. No external API or logging of student text is configured.

## Repository map

- `aes/data.py`: corpus adapter, synthetic generation and grouped splits
- `aes/baseline.py`: conventional ML baseline
- `aes/transformer.py`: BERT fine-tuning and checkpoint selection
- `aes/metrics.py`: psychometric metrics and subgroup diagnostics
- `aes/compare.py`: aggregate comparative Markdown report
- `aes/predict.py`: local model inference
- `tests/test_core.py`: deterministic metric and data validation tests
- `reports/SMOKE_TEST.md`: actual synthetic baseline test record
- `MODEL_CARD.md`: intended use, limits and release checklist
- `.github/workflows/ci.yml`: baseline smoke workflow (local tests executed; hosted CI pending)

## Status and next steps

- [x] Data preparation, duplicate-safe split, baseline training and inference implemented and exercised on synthetic data
- [x] QWK, MAE and subgroup analysis unit tests passed
- [ ] Confirm real input fields, data provenance, and split coverage
- [ ] Execute BERT fine-tuning and evaluate a held-out real test set
- [ ] Add prompt-level, length/truncation, uncertainty and out-of-domain analysis
- [ ] Review aggregate results for privacy and reproducibility before publishing
- [ ] Independently explain architecture, training, QWK, label reliability, and subgroup error interpretation

## Reference

Crossley, S. A., Baffour, P., Tian, Y., Franklin, A., Benner, M., & Boser, U. (2024). A large-scale corpus for assessing written argumentation: PERSUADE 2.0. *Assessing Writing, 61*, 100865. https://doi.org/10.1016/j.asw.2024.100865

This prototype is independent of any employer or assessment provider.
