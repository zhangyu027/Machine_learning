# Version 2 — BERT real-data scoring and ELL subgroup evaluation

**Results recorded December 22, 2026 | AI-assisted educational measurement research prototype**

## Executive summary

On the internal held-out PERSUADE 2.0 test split (3,119 essays), BERT achieved QWK **0.8347** versus **0.7430** for TF-IDF + Ridge, an absolute gain of 0.0916 (12.3% relative). MAE decreased from 0.4764 to 0.3915 (17.8% reduction), and exact agreement increased by 8.27 percentage points. QWK improved for all reported ELL-status groups, with the observed ELL/non-ELL gap narrowing by approximately 64.9%. Directional error remains a concern: overall signed error increased and score-standardized ELL and non-ELL residuals diverged. These are descriptive internal research results, not a validated scoring product or a fairness certification.

## Data and provenance

- Source: PERSUADE 2.0 [official corpus repository](https://github.com/scrosseye/persuade_corpus_2.0), training release (CC BY 4.0); see the [research article](https://doi.org/10.1016/j.asw.2024.100865).
- Previously documented source CSV SHA-256: `f61319edd8bf16a982711ea0399fad59c05afaec05cdf0767f16a2c05c467e23`. The earlier [baseline results](V2_BASELINE_RESULTS.md) record 173,266 discourse rows deduplicated to 15,593 unique essays, group-aware split seed 42, score coverage 1–6 and 15 prompts in every partition.
- Internal splits: 9,355 training; 3,119 validation; 3,119 test. The raw CSV group field was confirmed as `ell_status`; Unknown denotes missing metadata. The documented protocol excludes the authors' separate official test release.
- The prior split audit found disjoint essay IDs and prepared exact-text split groups. A stable writer ID was not identified, so near-duplicate and unidentified-writer leakage remain possible. Random within-corpus evaluation does not establish generalization to unseen writers, prompts, schools, cohorts or assessments.
- Local baseline reproduction on December 22 matched the earlier reported validation and test metrics to displayed precision.
- The supplied comparison output `reports/real_comparison.md` explicitly reported identical evaluation-data fingerprints. The BERT metrics JSON recorded data mode `REAL_USER_SUPPLIED` and evaluation SHA-256 `8f6e0cefe67c47e983ad39610a63c257f4fcd061c4e1f12ec0ee00269345821a`. Matching evaluation fingerprints support comparison of held-out inputs; they do not establish that training inputs, source files or upstream model revisions were independently verified.
- Evidence: operator-provided local terminal logs, the printed BERT test metrics JSON, and the generated aggregate comparison, cross-checked against the prior baseline report. This documentation is a transcription and arithmetic review of those outputs, not an independent model rerun or inspection of local artifacts.

## Model and training

| Component | Recorded setting |
|---|---|
| Baseline | TF-IDF word unigrams/bigrams + Ridge regression |
| Transformer | Google BERT base uncased, one-output regression head |
| Objective | MSE; integer predictions rounded half-up and clipped to 1–6 |
| Device | Apple Silicon MPS (confirmed by training output) |
| PyTorch | 2.16.0 |
| Training | 3 epochs, 2,339 batches per epoch (7,017 total) |
| Batch size / maximum length | 4 / 512 tokens (run settings from the documented command; verify against actual local run_config.json) |
| Checkpoint selection | Highest validation QWK; epoch 3 |
| Demographic features | None at inference; ELL status used for subgroup evaluation |

The run logged newly initialized classifier weights at initialization, expected when adding the regression head to the pretrained encoder. All three epochs and evaluation of the selected saved checkpoint completed. The exact resolved upstream model revision, full training configuration (including random seed), code revision, train/validation split fingerprints and complete dependency versions should be checked against local records. A package freeze was written to `runs/environment-v2-bert.txt`; its contents were not supplied. GPU training may not be bitwise reproducible.

### Epoch progression (validation N=3,119)

| Epoch | Training loss | QWK | MAE | Exact agreement | Adjacent agreement | Signed error | Under-scoring | Over-scoring |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9379 | 0.7879 | 0.4572 | 57.17% | 97.27% | +0.2084 | 12.28% | 30.55% |
| 2 | 0.3597 | 0.8151 | 0.4136 | 60.82% | 97.95% | +0.0551 | 17.51% | 21.67% |
| 3 | 0.2435 | 0.8206 | 0.4190 | 60.53% | 97.79% | +0.0901 | 16.13% | 23.34% |

Epoch 3 had the highest validation QWK, the prespecified selection metric. Epoch 2 had slightly lower validation MAE and signed error. The test split was evaluated after checkpoint selection according to the supplied log. Do not use test results to select additional hyperparameters.

## Overall comparison

| Metric | Baseline validation | BERT validation | Baseline internal test | BERT internal test |
|---|---:|---:|---:|---:|
| N | 3,119 | 3,119 | 3,119 | 3,119 |
| QWK | 0.7341 | 0.8206 | 0.7430 | 0.8347 |
| MAE | 0.4861 | 0.4190 | 0.4764 | 0.3915 |
| Exact agreement | 54.41% | 60.53% | 54.31% | 62.58% |
| Adjacent agreement | 97.08% | 97.79% | 98.04% | 98.36% |
| Mean signed error | +0.0404 | +0.0901 | +0.0410 | +0.0991 |
| Under-scoring rate | 20.97% | 16.13% | 21.06% | 14.40% |
| Over-scoring rate | 24.62% | 23.34% | 24.62% | 23.02% |

BERT improves QWK, MAE, exact and adjacent agreement. Positive mean signed error (prediction minus human score) increased by 0.0580 rubric points, despite fewer under- and over-scoring cases. This reflects error direction and magnitude, not just frequency. QWK weights ordinal distance; it is sensitive to score prevalence and is not a measure of validity by itself.

### BERT test error distribution

The supplied 6×6 confusion matrix was checked against the overall metrics. Across 3,119 essays, 1,952 were exact matches, 1,116 differed by one point, and 51 differed by two or more points. The model tends toward the middle: 65/102 essays with human score 1 were predicted higher; 59/103 with human score 6 were predicted lower. The full matrix is retained locally; small aggregate cells are not reproduced here pending disclosure review.

## ELL subgroup diagnostics (internal test)

Group reporting threshold: N ≥ 30; common human score levels for standardized signed error: 2–5 (equal-weight mean of within-score residuals; at least five observations per group-score cell). Values are descriptive and rounded from the supplied results.

| ELL status | N | Baseline QWK | BERT QWK | Baseline MAE | BERT MAE | Baseline signed error | BERT signed error |
|---|---:|---:|---:|---:|---:|---:|---:|
| No | 2,682 | 0.7447 | 0.8319 | 0.4720 | 0.3952 | +0.0127 | +0.0984 |
| Yes | 278 | 0.6470 | 0.7976 | 0.5324 | 0.3489 | +0.3381 | +0.1043 |
| Unknown | 159 | 0.6704 | 0.7871 | 0.4528 | 0.4025 | 0.0000 | +0.1006 |

| ELL status | Baseline standardized signed error | BERT standardized signed error | BERT exact agreement | BERT adjacent agreement |
|---|---:|---:|---:|---:|
| No | -0.0246 | +0.0878 | 62.16% | 98.43% |
| Yes | -0.0251 | -0.0827 | 67.27% | 97.84% |
| Unknown | +0.1619 | +0.1981 | 61.64% | 98.11% |

- ELL QWK improved by approximately 0.1506, and ELL MAE fell by 34.5%. The non-ELL/ELL QWK gap decreased from 0.0977 to 0.0343 (~64.9% narrower, estimated from rounded baseline subgroup values).
- Unadjusted mean signed errors for BERT are similar across groups; however, BERT's common-score standardized residual is positive for non-ELL and negative for ELL, a gap of about 0.1706 rubric points. The baseline standardized residuals for those two groups were almost identical. This flags a score-conditional directional difference; it does not establish causality or formal DIF.
- Unknown status is a missingness group rather than a defined ELL category; its positive standardized residual warrants further analysis. Unequal group sizes and different score/prompt distributions limit direct QWK interpretation.
- The earlier audit noted five test group-score cells below 30 observations; the lower standardization support threshold does not imply stable subgroup estimates. Evaluate uncertainty and sensitivity to stricter support, prompt composition and length. No subgroup statistical significance is established.

## Limitations and next actions

1. Verify independent standalone Version 2 saved-model inference (pending). The evaluation script reloaded the selected checkpoint, but that is distinct from a separate CLI invocation.
2. Check full local training provenance: run_config.json, training_history.json, source hash, audit, split hashes, pinned upstream BERT revision, code revision, seed and package freeze. Preserve original artifacts; avoid overwriting or tuning on the internal test set.
3. Quantify 512-token truncation and error by essay length; run prompt-conditional and score-conditional analyses, accounting for writer/group dependence where possible.
4. Estimate confidence intervals for overall and subgroup metrics with appropriate paired/clustered resampling, inspect human rater reliability and missingness, and evaluate external generalization only after freezing the study design.
5. Do not claim causal fairness, formal DIF, validated high-stakes grading, or generalization to the published official test benchmark. Do not infer learner characteristics from text. Use only aggregate results after privacy review.

### Pending standalone inference command

Run from the project directory in the existing Python 3.11 Conda environment. This requires the trusted local checkpoint and is not a verified output:

```bash
conda activate student_scoring
python -m aes.predict --type transformer \
  --model runs/persuade-v2-bert/model --max-length 512 \
  --text "School gardens provide students with opportunities to learn about science, nutrition, and environmental responsibility."
```

A successful invocation would verify loading, tokenization and prediction of a fictional response; it would not establish the correct human score.

## Reproducibility artifact inventory (keep local)

- `data/raw/persuade.csv`, `data/persuade-v2/` (source and prepared text/demographic data)
- `runs/persuade-v2-audit.json`, `runs/environment-v2.txt`, `runs/environment-v2-bert.txt`
- `runs/persuade-v2-baseline/`, `runs/persuade-v2-bert/` (model, configuration/history where generated, aggregate metrics)
- `reports/real_comparison.md` (generated aggregate comparison, reviewed locally)

Only aggregate documentation is published by this update. No raw essays, individual records or model weights are uploaded. Earlier reports remain historical snapshots: [baseline results](V2_BASELINE_RESULTS.md), [original protocol](V2_PERSUADE_EXPERIMENT.md), and [synthetic smoke test comparison](synthetic_comparison.md).

This prototype is independent of any employer or assessment provider.
