# Interview package — verified V1 research

Pitch: I designed a pharmaceutical research benchmark using the real TDC hERG dataset, comparing traditional classifiers against pretrained tabular foundation models with scaffold-group-separated validation. The study uses RDKit molecular descriptors and fingerprints, audited duplicate/conflict handling, train-only model fitting, provenance tracking and discrimination/probability diagnostics. The objective is to understand small-data generalization, not to assert drug safety.

Topics to prepare:
- Why random molecular splitting can inflate scores through shared chemical series.
- Why Murcko scaffold isolation is stronger than exact duplicate removal but not an external validation guarantee.
- Why AUROC, average precision and Brier score answer different questions.
- Why TabPFN is in-context learning rather than task-specific gradient training.
- Why standardized molecular structure and assay metadata matter; conflicting labels are not automatically errors.
- How to compare reliability and similarity strata and avoid test-based model selection.
- Model weight licensing and reproducibility; differential costs and actual regulatory validation are future work.

Implementation phrasing: Designed a scaffold-separated pharmaceutical property benchmark comparing four classical baselines with TabPFN; implemented data lineage, molecular preprocessing, leakage controls and uncertainty diagnostics. Do not assert quantitative results, clinical deployment or affiliation with pharma companies.

**Verified resume-ready research bullet:** Built a scaffold-separated pharmaceutical tabular benchmark on 551 standardized molecules from a pinned TDC hERG distribution, comparing four classical models with TabPFN-v2. Random forest achieved 0.913 AUROC; TabPFN-v2 achieved 0.114 Brier score and 85.8% balanced accuracy on 111 test molecules. Independently verified prediction fingerprints and recalculated all metrics; investigated structural similarity and model trade-offs. Personal retrospective research, not deployment or regulatory evidence.

**Final V1 optional research comparison:** TabPFN-3 on the same 111 test molecules achieved 0.9138 AUROC, 0.9571 AP, 0.1071 Brier and 87.16% balanced accuracy. RF remains competitive (0.9127 AUROC). The difference is descriptive; TabPFN-3 gains specificity but loses sensitivity versus RF at the preset threshold. Explore unseen ADMET endpoints and scaffold-cluster uncertainty in V2 rather than overstate the difference. Non-commercial research checkpoint; no deployment claim.
