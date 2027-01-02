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


## Completed V2 — multi-endpoint pharmaceutical research

**60-second pitch:** I expanded the hERG study into four real TDC-derived ADMET endpoints, two classification and two regression. I implemented scaffold-separated evaluation with three predetermined seeds, source and checkpoint fingerprints, molecular error auditing, validation-only probability recalibration and conformal intervals. TabPFN-v2 improved Caco2 MAE by 7.74% over the best classical comparator and achieved DILI AUROC 0.7716. Random forest led bioavailability, and gradient boosting led microsome MAE. Microsome interval undercoverage demonstrated that uncertainty must be evaluated under distribution shift. These are retrospective results, not deployment or clinical validity.

| Interview question | Evidence-based answer |
|---|---|
| Why scaffold splitting? | Reduces exact scaffold leakage; cannot exclude analog overlap or pretraining contamination. |
| Does the foundation model always win? | No. DILI and Caco2 favor TabPFN on primary metrics, bioavailability RF, microsome HGB on MAE. |
| How did you handle chemistry failures? | Audited one positive-class bioavailability KekulizeException, excluded the failed row without changing valid representations. |
| How did you measure uncertainty? | Validation-only logistic recalibration and residual intervals; 200-resample cluster bootstrap by test scaffold. |
| Did intervals reach nominal 90%? | Caco2 89.96% mean, microsome 84.68%; no guarantee under scaffold shift. |
| How did you verify reproducibility? | Recorded source/feature/partition/checkpoint hashes; independently recomputed metrics and checked partition membership for three endpoints. DILI aggregate reproducibility only, no prediction CSV audit. |
| What would you do next? | ChEMBL assay metadata, units, censoring and chronology, preregister temporal/external holdouts, quantify paired uncertainty. |

**Resume-ready portfolio bullet:** Built a reproducible pharmaceutical ADMET foundation-model benchmark across four public datasets (3,006 endpoint-specific standardized molecules, 60 model-repeat evaluations), using scaffold-isolated splits, audited RDKit preprocessing and validation-only uncertainty calibration; achieved DILI AUROC 0.772 and reduced Caco2 MAE by 7.74% versus the strongest classical comparator, while documenting endpoint-specific limitations and interval undercoverage.

See [V2 results](../reports/V2_RESULTS.md) for exact metrics and verification scope. Do not frame this as commercial pharma employment, clinical deployment or regulatory evidence.


## V3 — ChEMBL assay-aware temporal validation: completed

**Pitch:** I extended the curated ADMET benchmark to official ChEMBL assay data and predeclared chronological validation. I ingested 24,925 binding IC50 activities for human EGFR, curated 7,745 canonical molecules and evaluated 2,871 later-publication molecules (2,551 novel scaffolds). All model families used the same fixed 900-molecule training sample. The mean baseline beat every learned model: MAE 1.0944 vs TabPFN-v2 1.2584; TabPFN coverage fell to 76.59% against nominal 90%. This is a credible negative generalization finding rather than a successful predictive deployment. I verified molecule, assay and document isolation, fingerprints, validation-based intervals and metrics.

| Interview question | Evidence-based answer |
|---|---|
| Why did you move from TDC mirrors to ChEMBL? | To demonstrate API lineage, measurement curation and realistic publication-year holdout. |
| Why did the foundation model fail to outperform the mean? | Test mean pIC50 rose from 6.8767 (sampled train) to 7.3860, and 88.85% of test molecules have new scaffolds. These are observed shifts, not causal attribution. |
| Why not tune until it wins? | Test outcomes are now known; changing the protocol would risk overfitting. Preregister a new validation cohort and train-size/assay-context study. |
| Did the uncertainty intervals work? | TabPFN reached 76.59% full-test coverage and 75.74% on novel scaffolds; the nominal 90% level did not hold under this shift. |
| What would you do in industry? | Reject deployment at current reliability; investigate assay comparability, time-specific calibration, measurement censoring and external validation. |

**Resume-ready research accomplishment:** Built an auditable ChEMBL-integrated pharmaceutical ML benchmark across 24,925 activity records and 7,745 standardized molecules, enforcing publication-year, molecule, assay and document separation. Independently verified five-model predictions on 2,871 later-publication molecules; identified foundation-model underperformance versus a mean baseline and 13.4 percentage-point conformal undercoverage, informing model risk and validation decisions.

See [V3 report](../reports/V3_RESULTS.md). V1–V3 are completed retrospective studies, not clinical deployment or prospective validation.
