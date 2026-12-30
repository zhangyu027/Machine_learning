# V3 | ETS-informed psychometric validation

**Status: implementation, synthetic unit tests, and empirical internal and screened separate-release evaluation complete (December 30, 2026).**  
This is a research extension of the completed V2 BERT experiment, not an ETS product, e-rater replication, or operational scoring certification.

## Versions

| Version | Purpose | Evidence |
|---|---|---|
| V1 | Synthetic pipeline smoke test | Artificial rubric-correlated essays; software verification only |
| V2 | TF-IDF + Ridge vs. fine-tuned BERT | Real PERSUADE 2.0 held-out internal test; n=3,119 |
| V3 | ETS-informed psychometric validation | Frozen checkpoint replication, uncertainty, linguistic baseline, subgroup diagnostics, screened separate-release evaluation; complete |

V1's perfect scores were a consequence of a deliberately easy synthetic construction; they are **not** performance on student writing. V3 does not reuse synthetic scores as research evidence.

## Starting point: verified V2 results

| Metric | TF-IDF + Ridge | BERT |
|---|---:|---:|
| QWK | 0.7430 | 0.8347 |
| MAE | 0.4764 | 0.3915 |
| Exact agreement | 54.31% | 62.58% |
| Adjacent agreement | 98.04% | 98.36% |
| Mean signed error (prediction − human) | +0.0410 | +0.0991 |

These are historical V2 user-supplied run logs, not new V3 outcomes. The two internal test metrics files share fingerprint `8f6e0cefe67c47e983ad39610a63c257f4fcd061c4e1f12ec0ee00269345821a`. V2 used 9,355 training, 3,119 validation and 3,119 internal test essays. BERT reduced error but exhibited greater aggregate overprediction. Its ELL Yes/No QWK was 0.7976/0.8319; score-standardized residuals were −0.0827/+0.0878. The Unknown category's score-standardized residual was +0.1981 (n=159). These are descriptive, not proof of fairness. Matching evaluation data does not establish identical training provenance.

## Empirical results

See the [completed V3 research report](../reports/V3_PSYCHOMETRIC_RESULTS.md). BERT internal QWK 0.8347; separate-release QWK 0.8294 (95% CI [0.8237, 0.8358]), MAE 0.3923, exact agreement 62.88%, adjacent agreement 97.97%. The screened subset retains 10,400 of 10,402 essays; two overlap records were removed before scoring. External conditional ELL residual gap −0.2620; mean signed error +0.0875; truncation rate 33.82%. These are research findings, not certification. The reports replicate all internal metrics and local artifact hashes across both runs.

## What's implemented in V3?

- Reload frozen V2 TF-IDF/Ridge and BERT checkpoints (no retraining or threshold tuning). Check original test fingerprint and reproduce five recorded metrics before evaluating the official separate test release.
- Train one additional transparent text-only Ridge model using nine simple linguistic proxies (length, lexical diversity, sentence/paragraph and connector measures). It is inspired by feature-based AES research, not a reproduction of e-rater.
- Report QWK, MAE, exact/adjacent agreement, signed error, Pearson r, confusion matrices, score distributions, severity-specific errors, and clipping/out-of-range and token-truncation diagnostics.
- Paired 95% percentile cluster-bootstrap intervals for overall and ELL agreement/error metrics and model deltas versus TF-IDF (1,000 replicates by default). Prompt, essay-length and truncation strata are descriptive.
- Compare ELL Yes versus No mean residuals within shared prompt/human-score cells; this is descriptive conditional error, not formal DIF.
- Reject cross-split ID and normalized exact-text overlap. Hash inputs, checkpoint files and run configuration; record dependency versions and evaluation settings. Output aggregate JSON only.

## Run locally

From the existing project directory, with the working Python 3.11 environment and dependencies already installed for V2:

```bash
cd /Users/yuzhang/projects/Machine_learning/12_transformer-student-response-scoring
conda activate student_scoring
python -m unittest v3.test_validate -v
```

Use your existing local V2 artifacts; do not regenerate the splits:

```bash
python -m v3.validate \
  --data data/persuade-v2 \
  --baseline-run runs/persuade-v2-baseline \
  --bert-run runs/persuade-v2-bert \
  --out runs/persuade-v3-internal \
  --device mps
```

After this passes, follow the [external screening protocol](EXTERNAL_SCREENING.md) to reproduce the screened subset. The raw file failed the overlap check; do not bypass that safeguard. Run the unchanged models against the derived local file after verifying release provenance and usage terms:

```bash
python -m v3.validate \
  --data data/persuade-v2 \
  --baseline-run runs/persuade-v2-baseline \
  --bert-run runs/persuade-v2-bert \
  --external data/raw/persuade_corpus_2.0_test_no_overlap.csv \
  --out runs/persuade-v3-external \
  --device mps
```

The external CSV must contain essay_id, full_text, holistic_essay_score, prompt_name, ell_status and competition_set=test. The tool deduplicates discourse rows at the essay level using the existing V2 normalization. It does not touch the original CSV, splits or checkpoints. Load only your trusted local joblib checkpoint. Use `--device cpu` if MPS is unavailable; differences in rounded model predictions trigger a mismatch, which should be investigated, not bypassed. Existing output directories cannot be overwritten. Read the local `validation.json` in each new output folder; do not publish it without privacy review.

## Validation boundary

The screened separate test release tests generalization within PERSUADE, not transfer to ETS, TOEFL, or another assessment. Real V3 aggregate results have been reviewed from two local reports, not independently rerun from raw data or weights. No separate human rater scores, independent outcome measures, rubric expert reviews, or dependable writer identifiers were supplied. Near-duplicate text and unknown shared writers can still escape overlap checks. The bootstrap intervals are conditional on fitted models and on the available grouping; they omit training variability and are not formal fairness or deployment decisions. No automated student placement, grading or high-stakes use is supported.

See [validation protocol](VALIDATION_PROTOCOL.md), [literature review](LITERATURE_REVIEW.md), [results template](RESULTS_TEMPLATE.md) (historical template), and [interview package](INTERVIEW_PACKAGE.md).
