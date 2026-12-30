# V3 validation protocol (pre-analysis plan)

## Research questions and evidence

| Question | Planned evidence | Interpretation |
|---|---|---|
| Can V2 be reproduced from saved artifacts? | Test fingerprint and exact numerical parity (absolute tolerance 1e-8) on five rounded-score metrics | Necessary integrity check, not evidence of test independence or original training provenance |
| Does BERT improve scoring agreement and error? | QWK and MAE primary; paired bootstrap differences relative to TF-IDF; exact/adjacent secondary | Report direction, magnitude and uncertainty, including unfavorable results |
| Is the gain worth greater complexity? | Additional fixed linguistic-feature Ridge comparator, fitted on V2 training only | Contrast feature-based and contextual architectures; not an e-rater benchmark |
| Does the score distribution match human scoring? | Confusion matrix, human/predicted marginals, Pearson correlation, signed and absolute errors by human score, off-by-more-than-one rate | Inspect score compression and systematic over/underscoring |
| Do error patterns differ across populations? | ELL group QWK, MAE, residuals, paired intervals; conditional Yes–No gaps | Descriptive evidence of differential prediction; no causal claim or formal DIF |
| Does performance generalize? | Untuned official PERSUADE 2.0 test release, exact ID/text overlap check | Same-corpus release generalization; not external construct or population validity |
| Is the model sensitive to long essays? | Prompt, whitespace word-count bins and actual tokenizer truncation strata | Descriptive; no claims of causal effect |

## Pre-specified analysis

1. Record the release source, file hash, training configuration and software versions. Locate V2 train/validation/test files and saved baseline/BERT. Preserve them. The V2 internal test SHA256 is fixed in code; local metrics must also match. Exact reproducibility may fail on different hardware or library versions.
2. Check required fields, 1–6 rubric score scale, duplicate IDs, exact normalized text and original split-group identities; reject cross-part overlap. Official test input must be tagged test only. Do not add it to V2 splits or select a hyperparameter from its results. Record limitations (unknown writer IDs, no near-duplicate audit; hash cannot attest historical training files).
3. Freeze V2 models and saved tokenizer length. Train linguistic comparator on training only: standardized nine surface features, Ridge alpha=10, lsqr solver. No demographic/prompt input, no fitting on either test. Use the V2 half-up rounding and clip to 1–6 for all models. Group fields are used for analysis only.
4. Compute primary and secondary metrics. Higher QWK and lower MAE are desirable; no universal pass cutoff is implied. Positive signed error means overprediction. Distinguish raw correlation from agreement; adjacent agreement may mask systematic misclassification.
5. Resample available split groups in parallel for all three models (seed 42, 1,000 replicates, percentile 2.5/97.5). Each draw reuses the same clusters for the models. Report the model-minus-TF-IDF deltas (positive QWK, negative MAE favor the comparator). Require at least 20 groups and 80% valid replicates for intervals (and at least 20 valid replicates); undefined QWK is null. These intervals are conditional on the fitted models; multiple exploratory intervals are not adjusted for multiplicity.
6. Subgroup reporting: n>=30, preserve Unknown as a distinct group; drop smaller strata. Compare within jointly supported prompt × human score cells (at least 10 members each in Yes and No); equal weight across common cells, Yes residual minus No residual. No uncertainty interval for this conditional statistic; include cell count, describe selection and imbalance. A group disparity may reflect rubric, item, population or measurement differences, and is not in itself causal evidence.
7. Run the unchanged models against the official separate PERSUADE 2.0 test release after checking integrity. Report internal/external results separately and retain inconvenient results. Never calibrate on test; follow-up experiments must predefine new train/validation data and a separate untouched holdout.
8. Log only aggregates and hashes in an ignored runs directory. Review any reports before publication; publish no student text, IDs, individual scores, raw files, or weights.

## What remains necessary before operational use

- Independent human-human agreement and adjudication; rater severity and reliability analysis, rubric coverage and expert qualitative review of flagged errors.
- Independent writing construct measures and criteria; appropriately licensed different assessments with comparable rubric or explicit linking, and prompt/writer/administration replication.
- Fairness evaluation with supporting cell sizes, uncertainty, score-level controls, intersectional and accessibility review; examine differential prediction with a justified reference criterion. ELL disparity alone is not formal DIF. Item-level IRT/DIF cannot be identified from a single holistic essay score per student.
- Consequential validity, human escalation, appeals, privacy governance, monitoring, adversarial/off-topic response handling, and evaluation against the intended use. ETS publications do not establish universal thresholds or endorsement of this project.

**Execution update (December 30, 2026):** the computational evaluation is complete. The original protocol is preserved above; the overlap gate stopped the unmodified external release. The documented screening removed two overlapping records without inspecting outcomes and evaluated the remaining 10,400 essays. See [screening record](EXTERNAL_SCREENING.md) and [empirical results](../reports/V3_PSYCHOMETRIC_RESULTS.md). This is not operational psychometric validation.
