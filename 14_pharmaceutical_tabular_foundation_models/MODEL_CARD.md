# Model card — Project 14 V1

**Status:** research code and synthetic pipeline fixtures checked; real data, RDKit integration and checkpoint inference pending on user's Mac.

Fixed classical comparators: prevalence, L2 logistic regression (training-only standardization, C=1), 300-tree random forest, histogram gradient boosting. Identical input columns for all. TabPFN-v2 official v2_default classification checkpoint, 4 estimators, CPU, fixed seed. Optional TabPFN-3 binary-specialized checkpoint only after accepting its non-commercial research terms. No task-specific pretraining or fine-tuning. Record model ID, filename, revision, SHA256 and environment; no weights distributed.

Intended use: retrospective research comparing tabular algorithms for a single TDC hERG binary endpoint on unseen scaffolds. Not a clinical risk predictor, regulatory evidence, drug design recommendation or substitute for experimental assays. No individual compound prediction API exposed. Positive labels denote measured blocker category, not patient-level disease. Report validation and test metrics; fixed 0.5 decision threshold for descriptive sensitivity and specificity, not recommended laboratory cutoffs.

Limits: one small endpoint, fixed split, imperfect molecular standardization, assay heterogeneity, analog overlap, uncertain pretraining/benchmark exposure and no independent external or prospective validation. Calibration metrics are descriptive. A synthetic pretraining claim is not independently verified proof of no benchmark leakage. Model licenses differ; v2 has attribution requirement; v3 is non-commercial, do not apply its outputs to commercial decisions. No performance claims before verified real runs.
