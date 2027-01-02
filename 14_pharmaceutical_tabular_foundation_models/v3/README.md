# Project 14 V3 — ChEMBL assay-aware temporal validation

**Completed: real ChEMBL retrieval, five-model evaluation and independent artifact verification. See [V3 results](../reports/V3_RESULTS.md).** This is an additive research package; V1/V2 remain unchanged. No clinical, commercial, prospective or external performance claim.

## Fixed research question

Can tabular foundation models generalize to later-published experimental potency measurements on **human EGFR (CHEMBL203)** compared with classical regression, including on new scaffolds? EGFR binding IC50 is a target-potency endpoint, not a new ADMET endpoint, therapeutic efficacy or patient-level outcome. The selected target is documented in [ChEMBL](https://www.ebi.ac.uk/chembl/explore/target/CHEMBL203) and [PubChem assay 69902](https://pubchem.ncbi.nlm.nih.gov/bioassay/69902). No compound optimization, synthesis, dose or treatment recommendations are provided.

### Prespecified design

| Component | Fixed rule |
|---|---|
| Source | Official EMBL-EBI ChEMBL REST API, queried current release; release before/after must match |
| Query | CHEMBL203, standard type IC50, assay type B (binding); full matching pagination or fail; ceiling 50,000 activities |
| Assay | Human single-protein target identity; curated direct relationship D, confidence 9; assay/document linkage must agree |
| Measurement | Equality relation only; positive finite standardized nM IC50; pIC50 = 9 − log10(nM); check agreement with reported pChEMBL when present (within 0.03) |
| Exclusions | Censored/unknown relation, non-nM, missing structures or year, flagged validity except manually validated, tagged potential duplicates, missing metadata, and recognized RDKit chemistry failures; first-failure reason counts |
| Publication windows | train 1990–2016; validation 2017–2019; test 2020–2024; outside dates excluded |
| Molecule rule | Canonical molecule assigned to earliest *eligible* window; later-window measurements removed before aggregation; within-window median target; report measurement count and range |
| Leakage audit | Exact standardized molecule, source molecule ID, assay ID and document ID disjoint across windows; year audit; minimum 30 distinct molecules per window |
| Novel scaffold subset | Test scaffolds absent from *both* full train and validation cohorts; same predictor and interval as primary test, suppress subgroup if n < 30 |
| Comparators | Mean, ridge, random forest, histogram gradient boosting, optional fixed TabPFN-v2 regression checkpoint |
| Evaluation | MAE, RMSE, R², signed bias; validation-only nominal 90% absolute-residual intervals and empirical coverage; test-scaffold bootstrap for MAE |
| Compute | CPU, one fixed seed 42, max 900 sampled training molecules shared by all models; no test-driven selection |

ChEMBL provides standardized activity units and pChEMBL definitions; this pipeline does not infer missing units or convert unstandardized source values. A publication-year split is a **retrospective proxy**, not an actual experimental or database availability date. The same ChEMBL release supplies all windows; this is not external dataset validation. Assay and document IDs are held out, but not all experimental conditions or analog series are independent, and confidence 9 does not guarantee consistent protocols. For truly strict scaffold separation the novel-scaffold subset is the relevant test subset; the full temporal test can contain seen scaffolds. No random comparison or multi-target evaluation implemented.

## Local execution

Use the existing Python 3.11 environment (no new environment needed):

```bash
cd /Users/yuzhang/projects/Machine_learning/14_pharmaceutical_tabular_foundation_models
git pull --ff-only origin main
PY=/opt/anaconda3/envs/pharma_tabular/bin/python
"$PY" --version
"$PY" -m pip install -e .
"$PY" -m unittest discover -s tests -p 'test_v3.py' -v
```

### 1. Fetch real ChEMBL records

```bash
"$PY" -m v3.cli fetch --out data/v3/egfr-raw
```

The API query pages all matches with deterministic ordering, then retrieves associated assay and document records in batches. It saves original response **text** in a JSON envelope with request URLs and hashes, plus parsed records, release identity and counts. No API key expected for the public endpoint; service limits may apply. User-run API retrieval succeeded for ChEMBL_37; the development environment did not independently retrieve the raw data. Retrieval may take several minutes or longer. It retries temporary HTTP 429/5xx and network failures. If the response exceeds the declared ceiling, metadata is missing, or the release changes, stop and share the error; do not truncate or change filters silently. Review [ChEMBL data usage terms](https://chembl.gitbook.io/chembl-interface-documentation/about) and source attribution.

### 2. Prepare the assay-aware temporal cohort

```bash
"$PY" -m v3.cli prepare \
  --snapshot data/v3/egfr-raw --out data/v3/egfr-prepared
cat data/v3/egfr-prepared/manifest.json
```

RDKit may take several minutes. Existing V1 features (12 descriptors, 256 Morgan bits, non-isomeric canonical parent/tautomer) are reused. Audit exclusions and missing metadata before benchmarking. If a window fails minimum size or leakage checks, stop; review cohort feasibility without choosing dates from performance. No guarantee the live release yields enough rows in every window/subgroup.

### 3. Classical benchmark first

```bash
"$PY" -m v3.cli benchmark \
  --prepared data/v3/egfr-prepared --out runs/v3/egfr-baselines
"$PY" -m v3.cli verify --run runs/v3/egfr-baselines
```

### 4. Combined TabPFN benchmark

Review [TabPFN-v2 regressor checkpoint terms](https://huggingface.co/Prior-Labs/TabPFN-v2-reg). Reuse the working V2 regression environment and checkpoint.

```bash
"$PY" -m v3.cli benchmark \
  --prepared data/v3/egfr-prepared --out runs/v3/egfr-tabpfn2 --foundation
"$PY" -m v3.cli verify --run runs/v3/egfr-tabpfn2
```

The combined run repeats classical baselines with identical partitions. The verifier checks hashes, molecule/assay/document temporal isolation, exact prediction membership and labels, validation-derived interval radius and held-out metrics (including novel-scaffold subgroup). It does not independently retrain models or establish absence of foundation pretraining overlap. Existing output directories are immutable; if one exists, check its contents rather than deleting or overwriting it.

### 5. Return results

```bash
open runs/v3/egfr-tabpfn2
```

Send **metrics.json** and the verifier's aggregate output first. Keep raw records, per-molecule predictions, partition files and model weights local; no publication of those files. If needed, perform further local checks. [Completed results](../reports/V3_RESULTS.md). Resume claims should include the negative generalization finding.

## Research literature

1. Zdrazil et al. (2024), [The ChEMBL Database in 2023](https://doi.org/10.1093/nar/gkad1004), Nucleic Acids Research. Official research database and curation.
2. Sheridan (2013), [Time-split cross-validation as a method for estimating the goodness of prospective prediction](https://doi.org/10.1021/ci400084k), JCIM. Motivation for chronology-aware assessment.
3. Hollmann et al. (2025), [Accurate predictions on small data with a tabular foundation model](https://doi.org/10.1038/s41586-024-08328-6), Nature.
4. Wu et al. (2018), [MoleculeNet](https://arxiv.org/abs/1703.00564), Chemical Science.
5. Angelopoulos and Bates (2023), [Conformal prediction: A gentle introduction](https://arxiv.org/abs/2107.07511). Coverage requires assumptions that may fail under distribution shift.
6. [Official ChEMBL REST API](https://www.ebi.ac.uk/chembl/api/data/docs) and [assay/activity documentation](https://chembl.gitbook.io/chembl-interface-documentation/frequently-asked-questions/chembl-data-questions).

## Limitations and next steps

The single-target binding IC50 cohort can combine assay conditions despite confidence filters; medians and the non-isomeric representation may conceal variation. Exact relation-only and nM-only filtering introduce selection effects, including censored weak binders. Publication year, not release date or measurement date, determines chronology. Later-window molecule exclusions change the target population; counts must be reported. The fixed cap limits data scaling. No assay protocol embeddings, cross-target generalization, independent external data or commercial validation. Calibration may under-cover on future chemistry. No model selection on the held-out test. If a later research version changes cutoffs or endpoint selection, label that as a new protocol.
