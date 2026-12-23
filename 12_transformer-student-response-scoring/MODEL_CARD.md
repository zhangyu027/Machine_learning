# Model card — research prototype

**Status (December 22, 2026):** Version 1 synthetic smoke test and standalone inference verified; Version 2 BERT training, validation-based checkpoint selection and internal test evaluation completed locally. No trained weights are distributed; standalone Version 2 saved-model inference remains pending. Research prototype only, not an operational scoring system.

## Intended use
Experimentation with ordinal essay scoring and human–machine agreement, and exploration of descriptive subgroup scoring errors. Use with public research data only, following dataset terms and appropriate privacy review.

## Excluded uses
High-stakes grading, admissions, educational placement, diagnosis, automated sanctions, decisions about individual learners, or replacement of trained raters. No fairness, disability, language proficiency, or protected-trait prediction from text is intended.

## Data
Synthetic data generator included for software verification. PERSUADE 2.0 is an optional external public research dataset (CC BY 4.0); no student responses or identifiable information are distributed. Document provenance, subgroup definitions, missingness, prompts, reference rater process, and limitations before interpreting real experiments.

## Version 2 model and evaluation

Google BERT base uncased with a one-output regression head; predictions rounded half-up and clipped to rubric scores 1–6. Fine-tuning ran for three epochs on Apple Silicon MPS using PyTorch 2.16.0; epoch 3 was selected by highest validation QWK (0.8206). The PERSUADE training release was deduplicated into 15,593 essays: 9,355 training, 3,119 validation and 3,119 internal test. The official test release was not used in the documented internal experiment. ELL metadata was used for evaluation, not as an inference feature.

| Internal test (N=3,119) | TF-IDF + Ridge | BERT |
|---|---:|---:|
| QWK | 0.7430 | 0.8347 |
| MAE | 0.4764 | 0.3915 |
| Exact agreement | 54.31% | 62.58% |
| Adjacent agreement | 98.04% | 98.36% |
| Mean signed error | +0.0410 | +0.0991 |

The generated comparison reported matching evaluation-data SHA-256 for both models: `8f6e0cefe67c47e983ad39610a63c257f4fcd061c4e1f12ec0ee00269345821a`. This establishes matched evaluation inputs as recorded, not independently authenticated training provenance.

## Subgroup and scoring risks

| ELL status | N | Baseline QWK | BERT QWK | BERT MAE | BERT standardized signed error |
|---|---:|---:|---:|---:|---:|
| No | 2,682 | 0.7447 | 0.8319 | 0.3952 | +0.0878 |
| Yes | 278 | 0.6470 | 0.7976 | 0.3489 | -0.0827 |
| Unknown | 159 | 0.6704 | 0.7871 | 0.4025 | +0.1981 |

Agreement improved in all three reported groups, and the observed non-ELL/ELL QWK gap narrowed from 0.0977 to 0.0343. However, overall signed error increased; positive values indicate average over-scoring relative to human reference scores. Standardized errors over shared score levels 2–5 diverge between ELL and non-ELL; unknown status is missing metadata. Extremes of the rubric exhibit regression toward the middle. These descriptive results do not establish fairness, causal discrimination, formal DIF, statistical significance, or suitability for consequential decisions.

Results and evidence boundaries: [Version 2 BERT results](reports/V2_BERT_RESULTS.md). The comparison and metrics were supplied from local execution; model weights, source data and the full run configuration were not independently inspected. Verify the pinned upstream revision, actual training artifacts, split hashes and package versions locally. No stable writer ID was identified, so unidentified-writer and near-duplicate leakage cannot be excluded.

## Evaluation limitations
Single internal held-out split, fixed ordinal score mapping, limited input length, possible prompt and writer dependence, non-causal subgroup comparison, and potentially biased reference labels. QWK and subgroup QWK can vary with score prevalence. The score-standardized residual uses equally weighted shared score levels rather than a causal adjustment or formal DIF test.

## Release checklist
- Verify independent standalone Version 2 saved-checkpoint inference with the local CLI (pending); do not interpret a fictional prediction as a human-validated grade.
- Record dataset release and checksum, writer/group split handling, package versions, model checkpoint revision, hyperparameters and seed.
- Record train/validation/test counts, score/prompt distributions, truncation and demographic missingness.
- Report QWK, MAE, confusion matrix, signed errors and subgroup metrics with uncertainty, appropriate suppression, prompt-conditional sensitivity, and rater reliability where available.
- Review error cases securely; do not publish student text, IDs or small cells.
- Avoid reporting synthetic scores as a scientific result.
- Independently reproduce and explain the work before describing it on a résumé or in an interview.
