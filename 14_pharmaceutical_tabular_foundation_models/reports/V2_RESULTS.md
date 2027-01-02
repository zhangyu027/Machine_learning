# V2 multi-endpoint ADMET evaluation — completed

Four TDC-derived public molecular-property mirror snapshots, 3,127 source records and 3,006 endpoint-specific standardized molecules (not globally unique across datasets). Each endpoint has three predeclared scaffold partitions (42, 43, 44), five models, and 15 model-repeat results; 60 model-repeat evaluations total. No task-specific fine-tuning. V1 hERG remains separate.

## Headline findings

| Endpoint | Primary descriptive metric | Best classical | TabPFN-v2 | Interpretation |
|---|---|---:|---:|---|
| DILI | AUROC | 0.7256 logistic | 0.7716 | +0.0460 AUROC; TabPFN leads |
| Bioavailability | AUROC | 0.6267 RF | 0.6188 | RF leads by 0.0079; modest discrimination |
| Caco2 | MAE | 0.3987 HGB | 0.3679 | 7.74% lower MAE for TabPFN |
| Microsome | MAE | 32.1035 HGB | 33.0490 | HGB leads MAE; TabPFN leads RMSE and R² |

These are descriptive retrospective results; no formal superiority test or clinical claim. Raw classification scores are primary, with recalibration reported separately. Target units are the mirror source Y scale; absolute errors are not comparable across endpoints.

## Data and splits

| Endpoint | Source rows | Clean | Invalid | Collapsed/excluded after featurization | Different-label canonical molecules | Test sizes (42/43/44) |
|---|---:|---:|---:|---:|---:|---|
| dili | 475 | 474 | 0 | 1 | 0 | 95/95/95 |
| bioavailability | 640 | 635 | 1 | 4 | 0 | 127/127/128 |
| caco2 | 910 | 809 | 0 | 101 | 65 | 201/156/197 |
| microsome | 1102 | 1088 | 0 | 14 | 8 | 223/219/173 |

Bioavailability excluded one positive-class row due to a RDKit KekulizeException; four further consistent records collapsed. Caco2 combines differing values for 65 canonical molecules (151 rows affected); microsome for eight (17 rows). Regression labels are median-aggregated; assay heterogeneity and stereochemistry loss can be consequential. Tautomer enumeration warnings signal imperfect standardization. No seed selection or test-based tuning.

## Results (mean ± sample SD over three repeats)

### dili — classification

**Raw predictions**

| Model | auroc | ap | brier | log_loss | bias |
|---|---:|---:|---:|---:|---:|
| hist_gradient_boosting | 0.7228 ± 0.0116 | 0.6901 ± 0.0420 | 0.2863 ± 0.0175 | 1.4876 ± 0.0748 | 0.0120 ± 0.0132 |
| logistic | 0.7256 ± 0.0469 | 0.7690 ± 0.0412 | 0.2713 ± 0.0362 | 1.0058 ± 0.1704 | -0.0222 ± 0.0364 |
| prevalence | 0.5000 ± 0.0000 | 0.4947 ± 0.0000 | 0.2500 ± 0.0000 | 0.6931 ± 0.0000 | 0.0041 ± 0.0010 |
| random_forest | 0.6983 ± 0.0110 | 0.6959 ± 0.0323 | 0.2251 ± 0.0067 | 0.6453 ± 0.0215 | 0.0531 ± 0.0085 |
| tabpfn2 | 0.7716 ± 0.0224 | 0.7757 ± 0.0192 | 0.2073 ± 0.0115 | 0.6416 ± 0.0433 | 0.0166 ± 0.0119 |

**Calibrated predictions**

| Model | auroc | ap | brier | log_loss | bias |
|---|---:|---:|---:|---:|---:|
| hist_gradient_boosting | 0.7228 ± 0.0116 | 0.6901 ± 0.0420 | 0.2225 ± 0.0079 | 0.6547 ± 0.0319 | 0.0360 ± 0.0280 |
| logistic | 0.7256 ± 0.0469 | 0.7690 ± 0.0412 | 0.2185 ± 0.0173 | 0.6249 ± 0.0385 | 0.0487 ± 0.0123 |
| prevalence | 0.5000 ± 0.0000 | 0.4947 ± 0.0000 | 0.2500 ± 0.0000 | 0.6931 ± 0.0000 | 0.0035 ± 0.0030 |
| random_forest | 0.6983 ± 0.0110 | 0.6959 ± 0.0323 | 0.2525 ± 0.0051 | 0.7735 ± 0.0368 | 0.1101 ± 0.0331 |
| tabpfn2 | 0.7716 ± 0.0224 | 0.7757 ± 0.0192 | 0.2074 ± 0.0112 | 0.6395 ± 0.0504 | 0.0439 ± 0.0266 |

TabPFN-v2 per-repeat raw primary metric and conditional test-scaffold bootstrap interval:

| Seed | Train | Validation | Test | Test scaffolds | Primary metric | 95% bootstrap interval |
|---:|---:|---:|---:|---:|---:|---|
| 42 | 283 | 96 | 95 | 37 | 0.7651 | [0.6570, 1.0000] (199 valid) |
| 43 | 283 | 96 | 95 | 41 | 0.7531 | [0.6903, 0.9668] (200 valid) |
| 44 | 284 | 95 | 95 | 39 | 0.7965 | [0.6664, 0.9496] (200 valid) |

### bioavailability — classification

**Raw predictions**

| Model | auroc | ap | brier | log_loss | bias |
|---|---:|---:|---:|---:|---:|
| hist_gradient_boosting | 0.5945 ± 0.0089 | 0.8184 ± 0.0193 | 0.1964 ± 0.0122 | 0.9529 ± 0.0589 | 0.1222 ± 0.0020 |
| logistic | 0.5486 ± 0.0307 | 0.7959 ± 0.0057 | 0.2590 ± 0.0150 | 1.4058 ± 0.1187 | 0.0148 ± 0.0192 |
| prevalence | 0.5000 ± 0.0000 | 0.7696 ± 0.0035 | 0.1773 ± 0.0019 | 0.5397 ± 0.0042 | -0.0010 ± 0.0038 |
| random_forest | 0.6267 ± 0.0720 | 0.8395 ± 0.0283 | 0.1667 ± 0.0108 | 0.5172 ± 0.0319 | 0.0279 ± 0.0178 |
| tabpfn2 | 0.6188 ± 0.0777 | 0.8210 ± 0.0353 | 0.1706 ± 0.0116 | 0.5279 ± 0.0334 | 0.0430 ± 0.0120 |

**Calibrated predictions**

| Model | auroc | ap | brier | log_loss | bias |
|---|---:|---:|---:|---:|---:|
| hist_gradient_boosting | 0.5945 ± 0.0089 | 0.8184 ± 0.0193 | 0.1783 ± 0.0127 | 0.5476 ± 0.0277 | -0.0129 ± 0.0228 |
| logistic | 0.5483 ± 0.0310 | 0.7915 ± 0.0081 | 0.1793 ± 0.0083 | 0.5498 ± 0.0191 | -0.0194 ± 0.0141 |
| prevalence | 0.5000 ± 0.0000 | 0.7696 ± 0.0035 | 0.1773 ± 0.0019 | 0.5398 ± 0.0041 | -0.0026 ± 0.0059 |
| random_forest | 0.6267 ± 0.0720 | 0.8395 ± 0.0283 | 0.1690 ± 0.0164 | 0.5263 ± 0.0453 | 0.0101 ± 0.0155 |
| tabpfn2 | 0.6188 ± 0.0777 | 0.8210 ± 0.0353 | 0.1723 ± 0.0186 | 0.5405 ± 0.0506 | -0.0024 ± 0.0098 |

TabPFN-v2 per-repeat raw primary metric and conditional test-scaffold bootstrap interval:

| Seed | Train | Validation | Test | Test scaffolds | Primary metric | 95% bootstrap interval |
|---:|---:|---:|---:|---:|---:|---|
| 42 | 380 | 128 | 127 | 71 | 0.5500 | [0.4400, 0.6811] (200 valid) |
| 43 | 380 | 128 | 127 | 77 | 0.7030 | [0.6002, 0.8486] (200 valid) |
| 44 | 381 | 126 | 128 | 73 | 0.6034 | [0.4985, 0.7688] (200 valid) |

### caco2 — regression

**Raw predictions**

| Model | mae | rmse | r2 | bias | coverage_90 | interval_width |
|---|---:|---:|---:|---:|---:|---:|
| hist_gradient_boosting | 0.3987 ± 0.0317 | 0.5047 ± 0.0243 | 0.6497 ± 0.0496 | 0.0632 ± 0.0708 | 0.8918 ± 0.0266 | 1.5828 ± 0.0450 |
| mean | 0.6891 ± 0.0526 | 0.8628 ± 0.0575 | -0.0155 ± 0.0152 | 0.0959 ± 0.0619 | 0.8357 ± 0.0628 | 2.3383 ± 0.1871 |
| random_forest | 0.4271 ± 0.0084 | 0.5547 ± 0.0277 | 0.5786 ± 0.0360 | 0.0724 ± 0.0607 | 0.8681 ± 0.0140 | 1.5826 ± 0.0696 |
| ridge | 0.5385 ± 0.0025 | 0.6795 ± 0.0078 | 0.3633 ± 0.1000 | 0.1192 ± 0.0515 | 0.9197 ± 0.0271 | 2.3701 ± 0.1323 |
| tabpfn2 | 0.3679 ± 0.0055 | 0.4644 ± 0.0116 | 0.7043 ± 0.0244 | 0.0501 ± 0.0480 | 0.8996 ± 0.0321 | 1.5254 ± 0.1096 |

TabPFN-v2 per-repeat raw primary metric and conditional test-scaffold bootstrap interval:

| Seed | Train | Validation | Test | Test scaffolds | Primary metric | 95% bootstrap interval |
|---:|---:|---:|---:|---:|---:|---|
| 42 | 443 | 165 | 201 | 90 | 0.3741 | [0.3134, 0.4730] (200 valid) |
| 43 | 516 | 137 | 156 | 90 | 0.3635 | [0.2912, 0.4475] (200 valid) |
| 44 | 440 | 172 | 197 | 90 | 0.3660 | [0.3057, 0.4197] (200 valid) |

### microsome — regression

**Raw predictions**

| Model | mae | rmse | r2 | bias | coverage_90 | interval_width |
|---|---:|---:|---:|---:|---:|---:|
| hist_gradient_boosting | 32.1035 ± 0.3938 | 45.3664 ± 1.7486 | 0.1444 ± 0.1039 | -7.6555 ± 4.7018 | 0.8697 ± 0.0026 | 146.7077 ± 27.4298 |
| mean | 37.3580 ± 1.3088 | 50.2073 ± 1.6707 | -0.0431 ± 0.0064 | -10.1867 ± 0.8136 | 0.8232 ± 0.0615 | 146.8377 ± 71.8381 |
| random_forest | 33.1934 ± 1.3342 | 45.5506 ± 0.9779 | 0.1395 ± 0.0640 | -6.8589 ± 3.0792 | 0.8542 ± 0.0236 | 138.0941 ± 35.6018 |
| ridge | 41.0555 ± 1.0865 | 54.3989 ± 1.7000 | -0.2286 ± 0.1225 | -5.5539 ± 2.4131 | 0.8823 ± 0.0189 | 175.4592 ± 7.2330 |
| tabpfn2 | 33.0490 ± 2.9388 | 44.6049 ± 1.9337 | 0.1768 ± 0.0269 | -2.7237 ± 4.0808 | 0.8468 ± 0.0306 | 131.7787 ± 10.9289 |

TabPFN-v2 per-repeat raw primary metric and conditional test-scaffold bootstrap interval:

| Seed | Train | Validation | Test | Test scaffolds | Primary metric | 95% bootstrap interval |
|---:|---:|---:|---:|---:|---:|---|
| 42 | 638 | 227 | 223 | 142 | 35.9353 | [30.9190, 41.1653] (200 valid) |
| 43 | 639 | 230 | 219 | 142 | 30.0603 | [24.6920, 35.3978] (200 valid) |
| 44 | 648 | 267 | 173 | 142 | 33.1514 | [28.8110, 37.3307] (200 valid) |

## Calibration and uncertainty

DILI recalibration reduces TabPFN log loss from 0.6416 to 0.6395 but slightly worsens Brier and increases signed probability bias from +0.0166 to +0.0439. Bioavailability recalibration reduces TabPFN signed probability bias from +0.0430 to −0.0024 but worsens Brier and log loss. High AP on bioavailability should be compared against the high prevalence baseline AP 0.7696.

Caco2 TabPFN has mean nominal-90% interval coverage 89.96%, mean width 1.5254 and R² 0.7043; microsome TabPFN coverage is 84.68%, width 131.7787 and R² 0.1768. Microsome intervals under-cover by 5.32 percentage points; the narrower width is not automatically better. All microsome evaluated models under-cover on average. Calibration uses validation only; conditional coverage under scaffold shift is not guaranteed. Avoid interpreting means as confidence intervals, or bootstrap intervals as paired performance-difference tests.

## Artifact verification and provenance

The user supplied metrics for all four combined runs. Bioavailability, Caco2 and microsome prediction/partition CSVs were independently checked against their recorded SHA256 values, unique row keys, complete model-wise test membership and within-repeat scaffold separation. Raw and calibrated classification metrics (bioavailability) and regression metrics including coverage and width (Caco2/microsome) were recomputed from uploaded predictions; maximum absolute discrepancies were approximately 6.6e-8, 4.4e-16 and 8.5e-14 respectively. DILI baseline/combined/rerun metrics had matching source/feature/partition fingerprints; combined/rerun summary and per-repeat metrics agreed to floating-point precision, but prediction file hashes differ and no DILI prediction/partition CSV was independently checked in V2. This is artifact-level verification, not retraining, raw source verification, or proof of pretraining independence.

| Endpoint | Mirror revision | Source SHA256 | Feature SHA256 | Partition SHA256 | Prediction SHA256 |
|---|---|---|---|---|---|
| dili | 2e6ab6e0ef12873c5b78fa091c147b2c71be49d3 | e21812a9ad38aae4d3d52a115481d9f0f77e56e4627279f7c8220aa9629b52af | 8ca17f71476d2b9bbdec8ce045bb26ddd2828e44e9042c587594e05b118744f9 | 0aab13146c7ced5bb13d8a2c6915136a5dc0eb8318ff89f1c53800257030671f | 97d225756a6d3e705377f41c272d967b154a01c4f011444a33cabd0c4019167d |
| bioavailability | 5267a7673af1af5d4672702d4714563b9b3a561d | 1aa2d9670aef2a843f42c1569c1afc59158022c1735d52b3b0e2069ecdc544df | 4423f24c7cf15d2859068945a24735c2936810c291df1b26592ada6ea947339a | faaf26b28ceea695a27161bdf04df7485c5285b6284d83e02f6a0d24f120480d | 1b5308aca106549134e1dce30b8ddcef699647378cab11dda3634c825c08ae49 |
| caco2 | 19942bc947aa290cd639911d3aa70b07106a8912 | 3d6e0385d8e92802c564d37a79c25955de3a78bdba53a66b24f858d0dd0a3e3f | 02b7309128a9ca3bdb0bdbfa1ceb15e4550095fb85c340d1da4a3cd1454e850f | 560b87b577bbd99090f90ddf4dde7947f3d0b6ad2bd6e5520173172e1b0acb3e | 5df0cf818b2dfd5a97790a0c6f995eadda81f03d34fe7b5818efbe941a93f8be |
| microsome | 5e756e4a50e045416caeadfd043874724e67880c | 66368c54b56ec73f510eae57b75e47f11077672d77d11d97bafcb965ac5d2ce9 | 36c636c2e99b7180c48cdc62bdaebbb37951c7e48afa20343f94654ee8b1861e | ced9b276ecfaf9787187324b462ca265d832892c3f6751ef82ae93093809f050 | c553b140f5bd4b7fac86b20da388aef145a87e01f2314c63dc1efb718e8e6a79 |

Checkpoint identities (CPU, 4 estimators):
- classification: [Prior-Labs/TabPFN-v2-clf](https://huggingface.co/Prior-Labs/TabPFN-v2-clf), file `tabpfn-v2-classifier-v2_default.ckpt`, revision `275f19d2add9c2c0de38f9ebaded3856599fa2e7`, SHA256 `cf8c519c01eaf1613ee91239006d57b1c806ff5f23ac1aeb1315ba1015210e49`.
- regression: [Prior-Labs/TabPFN-v2-reg](https://huggingface.co/Prior-Labs/TabPFN-v2-reg), file `tabpfn-v2-regressor-v2_default.ckpt`, revision `4972a65a1b30806315c6f92499959ffbfc69a673`, SHA256 `2ab5a07d5c41dfe6db9aa7ae106fc6de898326c2765be66505a07e2868c10736`.

Recorded package versions across runs: huggingface-hub 2.9.0, numpy 2.4.6, pandas 2.3.3, rdkit 2026.9.3, scikit-learn 1.9.1, tabpfn 10.5.0, torch 2.16.0.

## Remaining limitations and future research

- Public third-party mirrors, not independently matched to official TDC or assay-source records. Preserve exact revision and source scale; confirm assay units before scientific interpretation.
- Repeated holdouts can overlap across repeats; endpoint-specific molecule counts must not be interpreted as unique across endpoints. No time/assay-aware independent validation or prospective validation.
- Scaffold grouping reduces exact scaffold/molecule overlap within each repeat, not all analog overlap. No benchmark/pretraining contamination exclusion. No claim of significance or clinical utility.
- V3: pre-register assay-aware and temporal ChEMBL splits, verify assay units and censoring, assess external generalization and compare calibrated/conformal uncertainty under shift. Learning curves and paired scaffold-level differences remain future work.

See [V2 protocol and references](../v2/README.md) and [V1 results](V1_RESULTS.md). Source data, per-molecule predictions, partitions and weights are not published.
