# Interview package — implementation ready, numerical results pending

Pitch: I designed a pharmaceutical research benchmark using the real TDC hERG dataset, comparing traditional classifiers against pretrained tabular foundation models with scaffold-group-separated validation. The study uses RDKit molecular descriptors and fingerprints, audited duplicate/conflict handling, train-only model fitting, provenance tracking and discrimination/probability diagnostics. The objective is to understand small-data generalization, not to assert drug safety.

Topics to prepare:
- Why random molecular splitting can inflate scores through shared chemical series.
- Why Murcko scaffold isolation is stronger than exact duplicate removal but not an external validation guarantee.
- Why AUROC, average precision and Brier score answer different questions.
- Why TabPFN is in-context learning rather than task-specific gradient training.
- Why standardized molecular structure and assay metadata matter; conflicting labels are not automatically errors.
- How to compare reliability and similarity strata and avoid test-based model selection.
- Model weight licensing and reproducibility; differential costs and actual regulatory validation are future work.

Resume phrasing before real results: Designed a scaffold-separated pharmaceutical property benchmark comparing four classical baselines with TabPFN; implemented data lineage, molecular preprocessing, leakage controls and uncertainty diagnostics. Do not assert quantitative results, clinical deployment or affiliation with pharma companies.
