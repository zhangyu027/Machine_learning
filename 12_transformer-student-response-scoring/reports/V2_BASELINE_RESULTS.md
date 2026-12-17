# Version 2 — Real-data TF-IDF + Ridge baseline (December 17, 2026)

**Status: PERSUADE 2.0 training-release corpus acquired, internal splits audited and baseline evaluated. Real-data BERT training and comparison pending.**

## Data and reproducibility

- Source: PERSUADE 2.0 [official corpus repository](https://github.com/scrosseye/persuade_corpus_2.0); training release only (all 15,593 unique essays marked `train`).
- 173,266 discourse rows collapsed to 15,593 essays; no missing essay text. Source SHA-256: `f61319edd8bf16a982711ea0399fad59c05afaec05cdf0767f16a2c05c467e23`.
- Group-aware split seed 42; 9,355 training, 3,119 validation, 3,119 internal test essays. All six rubric scores and 15 prompts appear in each partition.
- Essay IDs and prepared exact-text split groups are disjoint. No stable writer ID identified; near-duplicate and unidentified-writer leakage cannot be excluded.
- Primary subgroup: documented ELL status; missing status retained as Unknown. Data and model artifacts remain local; environment and split file hashes recorded locally. This is not a replication of the official held-out benchmark.

## Overall agreement

| Metric | Validation (n=3,119) | Internal test (n=3,119) |
|---|---:|---:|
| QWK | 0.7341 | 0.7430 |
| MAE | 0.4861 | 0.4764 |
| Exact agreement | 54.41% | 54.31% |
| Adjacent agreement | 97.08% | 98.04% |
| Signed error | +0.0404 | +0.0410 |
| Under-scoring rate | 20.97% | 21.06% |
| Over-scoring rate | 24.62% | 24.62% |

## ELL subgroup diagnostics (internal test)

| ELL status | N | QWK | MAE | Signed error | Over-scoring rate | Score-standardized signed error |
|---|---:|---:|---:|---:|---:|---:|
| No | 2,682 | 0.7447 | 0.4720 | +0.0127 | 23.15% | -0.0246 |
| Yes | 278 | 0.6470 | 0.5324 | +0.3381 | 40.29% | -0.0251 |
| Unknown | 159 | 0.6704 | 0.4528 | 0.0000 | 22.01% | +0.1619 |

ELL essays have lower QWK, larger MAE and more positive unadjusted residuals than non-ELL essays. At shared human-score levels 2–5, equal-weight standardized signed errors are nearly identical for the Yes and No groups. This suggests score-distribution differences may contribute to the aggregate signed-error gap; it does not establish the explanation, fairness or validity. Unknown is a missing-metadata group, not an ELL category.

The group reporting threshold is N=30. Standardization requires >=5 observations per group-score cell, distinct from the audit's 30-observation cell threshold; 5 test group-score cells fall below 30. Assess sensitivity to stricter cell support, prompt, length, reference score, and uncertainty before conclusions. No demographic features enter model inference. No claims of formal DIF, causal bias, statistical significance or operational validity.

## Next step

Run the pre-specified BERT comparison on the same fixed split, with validation-only checkpoint selection and a pinned upstream model revision. Apple Silicon MPS support was added but still requires a local smoke check. Do not tune using the test metrics.
