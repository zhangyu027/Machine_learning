# Model card — Project 14 V1

**Status:** real-data RDKit preparation, classical and TabPFN-v2/TabPFN-3 checkpoint inference completed on user's Mac; prediction artifact verification passed.

Fixed classical comparators: prevalence, L2 logistic regression (training-only standardization, C=1), 300-tree random forest, histogram gradient boosting. Identical input columns for all. TabPFN-v2 official v2_default classification checkpoint, 4 estimators, CPU, fixed seed. Optional TabPFN-3 binary-specialized checkpoint only after accepting its non-commercial research terms. No task-specific pretraining or fine-tuning. Record model ID, filename, revision, SHA256 and environment; no weights distributed.

Intended use: retrospective research comparing tabular algorithms for a single TDC hERG binary endpoint on unseen scaffolds. Not a clinical risk predictor, regulatory evidence, drug design recommendation or substitute for experimental assays. No individual compound prediction API exposed. Positive labels denote measured blocker category, not patient-level disease. Report validation and test metrics; fixed 0.5 decision threshold for descriptive sensitivity and specificity, not recommended laboratory cutoffs.

Limits: one small endpoint, fixed split, imperfect molecular standardization, assay heterogeneity, analog overlap, uncertain pretraining/benchmark exposure and no independent external or prospective validation. Calibration metrics are descriptive. A synthetic pretraining claim is not independently verified proof of no benchmark leakage. Model licenses differ; v2 has attribution requirement; v3 is non-commercial, do not apply its outputs to commercial decisions. See [verified V1 results](reports/V1_RESULTS.md); TabPFN-3 leads test AUROC 0.9138, AP 0.9571, Brier 0.1071 and balanced accuracy 0.8716, narrowly ahead of RF in AUROC; no general superiority claim.

TabPFN-3 binary checkpoint revision 24a16a89d245878b846555110985634aa2e656d7, user-run CPU inference completed, prediction artifact independently verified. Non-commercial research weights only. Sensitivity is 0.8784 versus RF 0.9054 at fixed 0.5; specificity improves to 0.8649 versus RF 0.7568. No clinical threshold recommendation.


## V2 — multi-endpoint research card

Four TDC-derived mirrors: DILI, bioavailability (binary), Caco2 and microsome clearance (continuous). Three fixed scaffold splits, common molecular features and training partitions; TabPFN-v2 classifier/regressor checkpoints on CPU, no fine-tuning. Validation-only logistic recalibration and regression absolute-residual conformal intervals. Results are endpoint-dependent: DILI and Caco2 favor TabPFN on primary descriptive metrics; bioavailability favors RF and microsome MAE favors HGB. Microsome TabPFN interval coverage 84.68% vs nominal 90%; do not treat nominal coverage as guaranteed under shift. No clinical/assay-time validation, no independently established mirror equivalence or pretraining independence. DILI aggregate/repeat metrics reviewed, but no independent prediction CSV check; remaining three endpoints' prediction/partition artifacts verified. Median regression aggregation can conceal assay heterogeneity. See [full V2 report](reports/V2_RESULTS.md) and [protocol](v2/README.md). No data or weights distributed.


## V3 — ChEMBL temporal assay research (completed)

Human EGFR binding IC50 from official ChEMBL API; direct confidence-9 assays and equality-relation standardized nM values only. Predict pIC50, not clinical efficacy. Fixed publication-year windows, earliest eligible molecule window, assay/document/molecule disjointness, strict later novel-scaffold subset, validation-derived prediction intervals. Classical and pinned TabPFN-v2 regression comparators; real-data execution and independent prediction-level verification completed. Publication time is not measurement or database availability time; no external dataset or prospective validation. See [V3 protocol](v3/README.md).


V3 uses ChEMBL_37, 7,745 canonical molecules, a fixed 900-molecule training sample and 2,871 held-out test molecules. Mean baseline outperforms all learned models (MAE 1.0944 vs TabPFN 1.2584); every model has negative R². TabPFN bias −0.7235 and nominal 90% coverage 76.59% indicate unreliable performance under this later-publication protocol. Do not deploy or use for drug selection or clinical claims. [V3 results](reports/V3_RESULTS.md) give checksums, independent verification and limitations.
