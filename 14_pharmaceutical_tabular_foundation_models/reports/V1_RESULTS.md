# V1 — Verified hERG mirror benchmark, TabPFN-v2

**Status:** user-run real-data molecular preparation and classical/TabPFN-v2 benchmark completed; prediction-artifact verification passed. Optional TabPFN-3 is a separate research extension, not included.

## Provenance

- Pinned scikit-fingerprints distribution of TDC hERG, revision 78955e93ddb84b5797bfa066d12ff85337d5c484, 655 rows (451 positive, 204 negative); not proven equivalent to the original 648-record Dataverse release.
- Source CSV SHA256: 5f7d7d88f2777da3c9d8f4bc087b79f80fdbecbd9e0ecb492375a54c7a2ef36e. Normalized tab SHA256: d6e7d65a9ff80228b77566e808137bc70576225b75241078abeab380b101c04d.
- Molecular preprocessing reported 0 invalid records, 28 conflicting records (14 canonical molecules), 76 consistent duplicate records removed, leaving 551 molecules. 331 train (222 positive; 218 scaffolds), 109 validation (73 positive; 77 scaffolds), 111 test (74 positive; 67 scaffolds).
- Prepared manifest and feature SHA256 match across baseline/combined runs: f3182eee3615cb3fb47aab6d56daa0ba68828e4f7e8c73b681b5ab59ab97a700. Source and feature bytes were not supplied for independent verification; recorded provenance and completed code path are evidence, not independent re-execution.
- Combined predictions SHA256 d4ffe699e37e18cdfd12d101bac23f06c9e1ba656588c4ed47c695257d0ad484 independently verified. All 1,100 rows (5 models x 220 validation/test molecules), matched molecular keys, scaffolds, labels and similarity values across models, no duplicate model/split/molecule rows or shared validation/test scaffolds. Train features not provided for independent train-overlap audit. All aggregate and similarity-stratified metrics recomputed and matched, and previous classical summary matched combined run.
- Python 3.11.18, RDKit 2026.9.3, sklearn 1.9.1, numpy 2.4.6, pandas 2.3.3; tabpfn 10.5.0, torch 2.16.0, huggingface-hub 2.9.0. CPU, 4 estimators, checkpoint Prior-Labs/TabPFN-v2-clf / tabpfn-v2-classifier-v2_default.ckpt, revision 275f19d2add9c2c0de38f9ebaded3856599fa2e7, recorded checkpoint SHA256 cf8c519c01eaf1613ee91239006d57b1c806ff5f23ac1aeb1315ba1015210e49. User-run checkpoint execution not independently repeated.

## Test performance (N=111; 74 positive)

| Model | AUROC | AP | Brier | Balanced accuracy | Sensitivity | Specificity |
|---|---:|---:|---:|---:|---:|---:|
| Prevalence | 0.5000 | 0.6667 | 0.2222 | 0.5000 | 1.0000 | 0.0000 |
| Logistic | 0.6910 | 0.8401 | 0.2884 | 0.6216 | 0.7838 | 0.4595 |
| Random forest | 0.9127 | 0.9543 | 0.1181 | 0.8311 | 0.9054 | 0.7568 |
| Histogram gradient boosting | 0.8817 | 0.9390 | 0.1342 | 0.8446 | 0.8514 | 0.8378 |
| TabPFN-v2 | 0.8974 | 0.9426 | 0.1143 | 0.8581 | 0.9054 | 0.8108 |

Random forest leads the prespecified primary AUROC and average precision. TabPFN-v2 leads Brier score and fixed-threshold balanced accuracy, with 67 TP, 7 FN, 30 TN and 7 FP vs RF 67 TP, 7 FN, 28 TN and 9 FP. Lower Brier does not alone establish probability calibration. Validation AUROC RF 0.8436 vs TabPFN 0.8075; RF validation Brier 0.1404 vs TabPFN 0.1459. No statistically significant superiority claim. Fit/prediction time (both splits, excludes checkpoint load) ~21.2s TabPFN vs 0.21s RF in this run, not a general hardware benchmark.

## Similarity strata (test)

| Model | Low similarity AUROC (58) | High similarity AUROC (53) | Low Brier | High Brier |
|---|---:|---:|---:|---:|
| Random forest | 0.8690 | 0.9481 | 0.1439 | 0.0899 |
| Histogram gradient boosting | 0.8329 | 0.9264 | 0.1681 | 0.0970 |
| TabPFN-v2 | 0.8425 | 0.9437 | 0.1486 | 0.0768 |

All three discriminate less well in the lower-similarity stratum (<0.4 maximum Tanimoto to training on 256-bit fingerprints). These small strata are descriptive only, not prospective evidence. No model universally wins. A stronger next study should predefine further scaffold/assay splits, calibration on validation only, uncertainty estimates respecting scaffold clusters, and external datasets rather than tune on the already observed test.

No clinical/production use or claims of drug safety. Optional TabPFN-3 has non-commercial model terms; review before use. No raw data or predictions committed.
