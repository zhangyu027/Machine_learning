# Project 14 — Pharmaceutical Tabular Foundation Models

**V1 | Completed and verified. V2 | Four real-data endpoints completed; aggregate results and three endpoint prediction/partition artifacts reviewed.**

See [V2 results](reports/V2_RESULTS.md) and [reproduction instructions](v2/README.md); V1 instructions and results below are preserved.

Research question: can pretrained tabular foundation models improve small-data molecular-property classification under scaffold-separated validation? This is a personal, research-only portfolio project, not clinical decision support, a regulatory safety claim, or a commercial model.

## Real source and industry context

- Therapeutics Data Commons (TDC) hERG Wang dataset: 648 labeled molecular records, binary classification (1 blocker, 0 non-blocker), originally reported in Wang et al. (2016). [Dataset description and CC BY 4.0 license](https://pytdc.arcell.ai/datasets/tox/hERG), [Harvard Dataverse DOI](https://doi.org/10.7910/DVN/21LKWG).
- Direct public [Dataverse file API](https://dataverse.harvard.edu/api/access/datafile/4259588), mapped by [TDC metadata](https://tdc.readthedocs.io/en/main/_modules/tdc/metadata.html). No PyTDC package dependency; original tab bytes and provenance are frozen locally. The API has not been contacted from this development environment; the user's first run verifies actual availability and schema.
- hERG blockade is an in-vitro liability endpoint used in pharmaceutical screening; it is not a diagnosis or proof of clinical cardiac safety. No drug selection, dosing or synthesis recommendations.
- V2 implements additional TDC-derived ADMET classification and regression endpoints. ChEMBL and independent assay validation remain planned.

## Architecture

```mermaid
flowchart LR
 A[TDC / Dataverse API] --> B[Immutable raw snapshot]
 B --> C[RDKit molecular standardization]
 C --> D[Duplicate and conflict audit]
 D --> E[Scaffold-group split]
 E --> F[Four classical models]
 E --> G[TabPFN zero-shot in-context classifier]
 F --> H[Paired evaluation]
 G --> H
 H --> I[Discrimination / calibration / similarity diagnostics]
```

| Component | Implementation |
|---|---|
| Molecular representation | 12 descriptors plus 256-bit radius-2 Morgan fingerprints |
| Leakage control | Canonical parent/tautomer, stereoisomer-conservative keys, conflicting labels excluded, Murcko scaffold groups isolated |
| Baselines | Training prevalence, logistic regression, random forest, histogram gradient boosting |
| Foundation model | TabPFN-v2 explicit checkpoint; optional research-only TabPFN-3 binary checkpoint |
| Evaluation | AUROC, average precision, Brier, log loss, balanced accuracy, sensitivity/specificity, structural similarity strata |
| Reproducibility | Snapshot/feature/prediction hashes, split manifest, checkpoint revision and hash, package versions |
| Status | Verified retrospective V1 results including TabPFN-3 |

## Run on macOS

Use Python 3.11 explicitly (avoids the earlier .venv/Conda conflict). From the repository root with a clean working tree:

```bash
git pull --ff-only origin main
cd 14_pharmaceutical_tabular_foundation_models
conda create -n pharma_tabular python=3.11 -y
/opt/anaconda3/envs/pharma_tabular/bin/python --version
/opt/anaconda3/envs/pharma_tabular/bin/python -m pip install -e .
/opt/anaconda3/envs/pharma_tabular/bin/python -m unittest discover -s tests -v
```

Use current package **rdkit**, not obsolete rdkit-pypi. If RDKit wheel installation fails on your Mac, stop and share the error rather than changing the feature representation. The development environment did not contain RDKit; chemistry unit test is therefore pending on your Mac.

### Step 1 — Download real data

```bash
/opt/anaconda3/envs/pharma_tabular/bin/python -m pharma14.cli fetch --out data/herg-raw
```

The original 648-row TDC tab file is expected to contain Drug_ID, Drug and Y. Download and schema failures stop before creating a valid snapshot. If Harvard Dataverse is unavailable, download the original file from the linked source and use the same fetch command with --input /path/to/herg.tab. This marks provenance as user-supplied, not a live API retrieval. No synthetic substitutes. If Dataverse rate-limits requests, use the pinned scikit-fingerprints Hugging Face mirror instead:

```bash
/opt/anaconda3/envs/pharma_tabular/bin/python -m pharma14.cli fetch --mirror --out data/herg-raw
```

The pinned mirror has 655 rows (451 positive, 204 negative, 4 exact duplicate rows in the user’s diagnostic), compared with 648 advertised for Dataverse/TDC. It is treated as a distinct source version, not the official 648-row benchmark. All 655 rows are retained before molecular preparation; record-level equivalence is not established. Original CSV and normalized tab are both hashed; generated row IDs are not used for modeling.

### Step 2 — Prepare scaffold-separated dataset

```bash
/opt/anaconda3/envs/pharma_tabular/bin/python -m pharma14.cli prepare \
  --snapshot data/herg-raw --out data/herg-prepared
cat data/herg-prepared/manifest.json
```

Actual split sizes and positive counts are audited; grouping prevents exact scaffold overlap, not all molecular similarity or historical assay overlap. The 5-fold stratified group assignment uses fold 0 as test, fold 1 validation, other folds training (approximate 60/20/20, not exact). All acyclic compounds share a conservative group. No split tuning based on scores.

### Step 3 — Classical models

```bash
/opt/anaconda3/envs/pharma_tabular/bin/python -m pharma14.cli benchmark \
  --prepared data/herg-prepared --out runs/herg-baselines
```

### Step 4 — TabPFN-v2

```bash
/opt/anaconda3/envs/pharma_tabular/bin/python -m pip install -e '.[foundation]'
/opt/anaconda3/envs/pharma_tabular/bin/python -m pharma14.cli benchmark \
  --prepared data/herg-prepared --out runs/herg-tabpfn2 --foundation tabpfn2
```

TabPFN-v2 is explicitly pinned to its official default classification checkpoint in [Prior-Labs/TabPFN-v2-clf](https://huggingface.co/Prior-Labs/TabPFN-v2-clf), not whatever model the current package defaults to. Review the model's Prior Labs license and attribution requirement. Checkpoint revision and actual local SHA256 are recorded. Inference uses CPU and four estimators, not fine-tuning. Download/access may require authenticating to Hugging Face and accepting current provider terms; never share tokens. User-run TabPFN-v2 checkpoint inference succeeded with tabpfn 10.5.0; prediction artifact independently verified. If loading fails, report the error rather than disabling checks or switching versions without recording it.

The combined run repeats all baselines under the exact same environment. Use this run for primary comparisons; preserve the earlier baseline results.

### Optional later — TabPFN-3 research comparator

TabPFN-3 weights have a **non-commercial license**; do not use for commercial or production purposes. Review [full model card and license](https://huggingface.co/Prior-Labs/tabpfn_3). If personally eligible and you accept the terms, run separately:

```bash
/opt/anaconda3/envs/pharma_tabular/bin/python -m pharma14.cli benchmark \
  --prepared data/herg-prepared --out runs/herg-tabpfn3 \
  --foundation tabpfn3 --accept-research-terms
```

This deliberately selects the documented binary-specialized checkpoint. Do not claim it is the default or newest TabPFN model. Newer 3.5 variants also have distinct non-commercial terms and are planned, not silently used.

## Save and report

Each run saves local predictions.csv and metrics.json. Send aggregate metrics.json and prepared manifest for review. Keep source data, per-compound predictions and checkpoint files local; no weights, data, credentials or claimed synthetic results in Git. Output directories are immutable (new path per run). [Results template](reports/V1_RESULTS.md), [data card](DATA_CARD.md), [model card](MODEL_CARD.md), [protocol](docs/RESEARCH_PROTOCOL.md), [interview guide](docs/INTERVIEW_PACKAGE.md).

## Research literature

1. Hollmann et al., [Accurate predictions on small data with a tabular foundation model](https://doi.org/10.1038/s41586-024-08328-6), Nature 637 (2025).
2. Grinsztajn et al., [TabPFN-3: Technical Report](https://arxiv.org/abs/2605.13986) (2026).
3. [TabPFN-3.5 technical report](https://arxiv.org/abs/2609.17895) (2026), future comparator.
4. Huang et al., [Therapeutics Data Commons: Machine Learning Datasets and Tasks for Drug Discovery and Development](https://arxiv.org/abs/2102.09548), NeurIPS Datasets and Benchmarks (2021).
5. Wu et al., [MoleculeNet: A Benchmark for Molecular Machine Learning](https://arxiv.org/abs/1703.00564), Chemical Science (2018).
6. Wang et al., ADMET evaluation in drug discovery. 16. Predicting hERG blockers by combining multiple pharmacophores and machine learning approaches, Molecular Pharmaceutics 13 (2016), 2855–2866. See TDC dataset reference above.

| Version | Research objective | Status |
|---|---|---|
| V1 | Real TDC small-data scaffold benchmark, fixed classical models and TabPFN | Completed; both foundation comparisons verified |
| V2 | Repeated scaffold splits, calibration and cluster uncertainty; additional ADMET classification and regression endpoints | [Completed; see verification scope](reports/V2_RESULTS.md) |
| V3 | ChEMBL EGFR assay-aware temporal regression and novel-scaffold test subset | [Completed; independently verified](reports/V3_RESULTS.md) |
| V4 | Model monitoring and research workflow packaging, subject to licenses | Planned |

## Verified V1 outcomes

On 111 test molecules, random forest AUROC 0.9127 vs TabPFN-v2 0.8974; TabPFN-v2 Brier 0.1143 and balanced accuracy 0.8581, best among evaluated models. See [V1 report](reports/V1_RESULTS.md) for verification, similarity diagnostics and limitations. The 655-row named mirror was used, not the original official 648-row benchmark.

The optional non-commercial research TabPFN-3 comparison also completed: test AUROC 0.9138, AP 0.9571, Brier 0.1071, balanced accuracy 87.16%. Its AUROC edge over random forest is only 0.0011; no significant superiority claim. See [final V1 results](reports/V1_RESULTS.md). V2 real-data runs are completed; prospective and external validation remain pending.



## Verified V2 outcomes

Four public TDC-derived endpoint snapshots (3,127 source records; 3,006 endpoint-specific standardized molecules), three fixed scaffold repeats each, 60 model-repeat evaluations. TabPFN-v2 leads DILI AUROC (0.7716 vs logistic 0.7256) and Caco2 MAE (0.3679 vs gradient boosting 0.3987). Random forest leads bioavailability AUROC (0.6267 vs 0.6188). Microsome gradient boosting leads MAE (32.1035 vs 33.0490), while TabPFN-v2 leads RMSE (44.6049) and R² (0.1768); its nominal 90% interval covers 84.68%. No universal superiority or clinical validity claim. See the [V2 report](reports/V2_RESULTS.md) for provenance, calibration, uncertainty, and DILI artifact-verification limitations.


## V3 — ChEMBL assay-aware temporal validation

[Start V3 here](v3/README.md). The fixed first cohort is human EGFR binding IC50 from the official ChEMBL API, with assay confidence and document metadata, audited exact-relation nM-only pIC50 regression, fixed publication-year windows, molecule/assay/document disjointness, and a strict novel-scaffold test subset. Classical models and the same pinned V2 TabPFN regressor are evaluated with validation-only intervals. This is retrospective target-potency research, not an additional ADMET endpoint, independent external validation or clinical performance. Offline tests, real API retrieval, model runs and artifact checks completed. See [V3 report](reports/V3_RESULTS.md). V1 and V2 results remain unchanged.


### Verified V3 finding

ChEMBL_37 EGFR binding IC50: 24,925 API activities, 7,745 canonical molecules after curation; 2,871 later-publication test molecules, including 2,551 novel-scaffold molecules. The training-mean baseline leads all five models (MAE 1.0944, R² −0.1809), while TabPFN-v2 yields MAE 1.2584, R² −0.5042 and nominal 90% interval coverage 76.59%. All models exhibit negative signed bias and negative R²; no deployment or clinical efficacy claim. [V3 report and verified artifact scope](reports/V3_RESULTS.md).
