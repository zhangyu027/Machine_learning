# V3 ChEMBL temporal assay benchmark — completed

**Status:** real ChEMBL API retrieval, curation, temporal holdout, five-model regression and independent artifact verification completed. No clinical or prospective performance claim. This is the prespecified single-target human EGFR binding IC50 study (CHEMBL203), not an ADMET endpoint.

## Main finding

The simple training-mean baseline outperformed all learned models on the later-publication test in MAE, RMSE and R². TabPFN-v2 achieved MAE 1.2584, R² −0.5042 and nominal-90% interval coverage 76.59%; the mean baseline achieved MAE 1.0944, R² −0.1809 and coverage 88.37%. All five models have negative R² and negative signed bias. This is a negative generalization result, not a failure of execution. Future models should be compared to the mean baseline, and current models should not be treated as reliable potency predictors.

## Data lineage and exclusions

Official ChEMBL API release **ChEMBL_37**; target CHEMBL203, standard_type IC50, assay_type B. User-run retrieval recorded 24,925 activity records, 2,264 assay records and 1,270 document records. 11,746 eligible measurements remained after first-failure exclusions (13,179 excluded).

| First-failure reason | Records |
|---|---:|
| non_direct_or_low_confidence_assay | 6,723 |
| censored_or_unknown_relation | 3,810 |
| potential_duplicate | 1,918 |
| validity_flag | 364 |
| outside_year_windows | 323 |
| non_nM_units | 30 |
| missing_structure_or_id | 9 |
| assay_document_mismatch | 1 |
| invalid_value | 1 |

636 later-window measurements excluded (207 validation, 429 test); 11,110 retained measurements aggregated into 7,745 canonical molecules, collapsing 3,365 within-window records. 2,156 molecules had multiple measurements; 1,886 had different target values. Median aggregation can conceal heterogeneity.

## Temporal protocol and observed cohort

| Window | Observed publication years | Molecules | Assays | Documents | Scaffolds | Source molecule IDs | Mean pIC50 |
|---|---|---:|---:|---:|---:|---:|---:|
| train | 1991–2016 | 3,035 | 482 | 296 | 1074 | 3,118 | 6.8806 |
| validation | 2017–2019 | 1,839 | 258 | 165 | 776 | 1,890 | 6.9670 |
| test | 2020–2024 | 2,871 | 545 | 267 | 1235 | 2,927 | 7.3860 |

900 of 3,035 training molecules sampled with fixed seed 42 for all models (fit mean pIC50 6.8767). The test has 2,551 novel-scaffold molecules (88.85%) and 320 seen-scaffold molecules. Novel scaffolds are absent from both full train and validation cohorts, including unsampled train rows. Primary temporal test is not entirely scaffold-disjoint.

## Held-out results

| Model | MAE | RMSE | R² | Signed bias | Coverage (nominal 90%) | Interval width | MAE bootstrap 95% interval |
|---|---:|---:|---:|---:|---:|---:|---|
| hist_gradient_boosting | 1.3152 | 1.5402 | -0.6539 | -0.7727 | 75.58% | 3.8500 | [1.2458, 1.3796] |
| mean | 1.0944 | 1.3015 | -0.1809 | -0.5094 | 88.37% | 3.6892 | [1.0435, 1.1502] |
| random_forest | 1.1781 | 1.3873 | -0.3418 | -0.6469 | 79.94% | 3.6640 | [1.1219, 1.2332] |
| ridge | 1.4458 | 1.7677 | -1.1786 | -0.5591 | 80.46% | 4.6500 | [1.3720, 1.5185] |
| tabpfn2 | 1.2584 | 1.4688 | -0.5042 | -0.7235 | 76.59% | 3.6898 | [1.1962, 1.3261] |

## Scaffold novelty subsets

| Model | Novel MAE | Novel RMSE | Novel R² | Novel bias | Novel coverage | Seen MAE | Seen RMSE | Seen R² | Seen bias | Seen coverage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| hist_gradient_boosting | 1.3405 | 1.5579 | -0.6494 | -0.8000 | 74.56% | 1.1130 | 1.3915 | -0.7049 | -0.5550 | 83.75% |
| mean | 1.1102 | 1.3132 | -0.1720 | -0.5030 | 88.63% | 0.9690 | 1.2038 | -0.2760 | -0.5599 | 86.25% |
| random_forest | 1.2015 | 1.4058 | -0.3431 | -0.6800 | 79.34% | 0.9915 | 1.2294 | -0.3309 | -0.3829 | 84.69% |
| ridge | 1.4700 | 1.7902 | -1.1779 | -0.5602 | 79.89% | 1.2525 | 1.5775 | -1.1910 | -0.5507 | 85.00% |
| tabpfn2 | 1.2807 | 1.4851 | -0.4989 | -0.7591 | 75.74% | 1.0807 | 1.3320 | -0.5622 | -0.4394 | 83.44% |

All five models have larger MAE on novel scaffolds than seen scaffolds. The mean baseline is best on both subsets in MAE. TabPFN novel MAE 1.2807 vs seen 1.0807; its coverage drops from 83.44% to 75.74%. The test mean pIC50 is approximately 0.509 higher than the sampled training mean; this observed target distribution shift is consistent with negative signed bias but is not a causal explanation. Full-test TabPFN coverage is 13.41 percentage points below nominal. Nominal intervals are not guaranteed under shift. Bootstrap intervals are conditional on the fitted model, not paired difference intervals or evidence of statistical superiority.

## Independent verification

Both CSV SHA256 hashes match; 7,745 unique partition molecules and 23,550 prediction rows (5 models × [1,839 validation + 2,871 test]). No cross-window canonical molecule, source molecule ID, assay ID or document ID overlaps. Publication years, fixed 900-row fit membership and novel-scaffold flags audited. Every model has exactly the expected validation and test molecules, matching labels and scaffold keys. Validation residual order statistics and symmetric interval endpoints agree; all reported test and subset metrics recompute with maximum absolute discrepancy 8.9e−16. No model retraining, raw API response/feature checksum recomputation or independent foundation-pretraining audit was performed. Bootstrap intervals are reported from user-run JSON, not independently recalculated.

| Artifact | Recorded SHA256 |
|---|---|
| API responses | `7d47ff64dcf00e1b3108094c494cbd0e80210dff51b17c2018d72d5e40dfeecb` |
| Parsed records | `e2fe72f01b8b123cb64ae9497be183f334148a01c2e587b5c1885bedb399988b` |
| Features | `0c9ab5ac9c5de02ba90e780d7a9d344fd91c2b62a29778c32e50ec0f26c2c308` |
| Partitions | `afe773d4ae147281d9c1a17afa9929f592884e6a03f9a0d0cfa13e159c455cf3` |
| Predictions | `5be5576ee0b4060ac3cfe0f6dcdb4fee37a795e21ff6631ef8e647e0a5270c11` |

TabPFN checkpoint: Prior-Labs/TabPFN-v2-reg, tabpfn-v2-regressor-v2_default.ckpt, revision `4972a65a1b30806315c6f92499959ffbfc69a673`, SHA256 `2ab5a07d5c41dfe6db9aa7ae106fc6de898326c2765be66505a07e2868c10736`, CPU, four estimators.
Recorded package versions: huggingface-hub 2.9.0, numpy 2.4.6, pandas 2.3.3, rdkit 2026.9.3, scikit-learn 1.9.1, tabpfn 10.5.0, torch 2.16.0.

## V1–V3 research synthesis

- V1 hERG: TabPFN-3 AUROC 0.9138 versus RF 0.9127 on 111 test molecules; small descriptive difference.
- V2 four endpoints: TabPFN-v2 leads DILI AUROC and Caco2 MAE; RF leads bioavailability AUROC; HGB leads microsome MAE. V2 microsome intervals under-cover (84.68%).
- V3 demonstrates that a more demanding chronology-aware cohort can overturn a favorable foundation-model story. Results do not establish chronology as the causal reason for the difference: endpoint, dataset, model task and protocol differ across versions.

## Limitations and future research

Publication year is a retrospective proxy, not data availability or measurement time. The cohort comes from the same ChEMBL release, not independent external validation. Censored and non-nM exclusions can select the outcome distribution; assay protocols and target constructs may differ even under confidence-9 direct-assay filters. Molecular standardization may merge stereoisomers. Fixed training cap 900 constrains scaling; no test-driven retuning, no prospective or clinical evaluation, no demonstrated absence of pretraining contamination. Future studies should preregister training-size sensitivity, assay-context covariates, chronological recalibration and independent assay/time validation. Do not reselect windows or optimize on the now-observed test.

See [V3 protocol](../v3/README.md), [V2 results](V2_RESULTS.md), [V1 results](V1_RESULTS.md). Raw data, individual molecules, per-molecule predictions, partitions and weights are not published.
