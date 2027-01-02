# Project 14 V2 — Multi-endpoint ADMET foundation-model benchmark

**Completed: all four real-data endpoints evaluated. See [V2 results and verification scope](../reports/V2_RESULTS.md).** V1 hERG is retained as a separate completed experiment. V2 expands the research design; it does not establish clinical or commercial performance.

| Key | TDC-derived mirror | Task | Pharmaceutical research relevance |
|---|---|---|---|
| dili | [DILI](https://huggingface.co/datasets/scikit-fingerprints/TDC_dili) | Binary | Liver-injury liability |
| bioavailability | [Bioavailability Ma](https://huggingface.co/datasets/scikit-fingerprints/TDC_bioavailability_ma) | Binary | Oral absorption/exposure |
| caco2 | [Caco2 Wang](https://huggingface.co/datasets/scikit-fingerprints/TDC_caco2_wang) | Regression | Cell permeability |
| microsome | [Clearance Microsome AZ](https://huggingface.co/datasets/scikit-fingerprints/TDC_clearance_microsome_az) | Regression | In-vitro metabolic clearance |

Sources are public research mirrors, not proprietary pharmaceutical assay databases. The source dataset cards link to original studies and TDC. Review their terms before use. The network fetch resolves the mirror revision and records the immutable source URL and exact bytes' SHA256; a locally supplied CSV records unverified revision. Actual schema and counts must be checked at runtime. Mirror counts and labels may differ from original TDC distributions. Targets remain in the source Y scale, without unit conversion or clinical thresholds. Confirm endpoint units from source documentation before interpreting absolute regression errors. No cross-endpoint transfer or multitask fitting is claimed.

## Run on your Mac

From the Machine_learning repo root, sync then enter the project. Reuse the existing Python 3.11 environment, not .venv.

```bash
git pull --ff-only origin main
cd 14_pharmaceutical_tabular_foundation_models
PY=/opt/anaconda3/envs/pharma_tabular/bin/python
"$PY" --version
"$PY" -m pip install -e .
"$PY" -m unittest discover -s tests -p 'test_v2.py' -v
```

From the project directory, start with a **single endpoint** (DILI):

```bash
"$PY" -m v2.cli fetch --dataset dili --out data/v2/dili-raw
"$PY" -m v2.cli prepare --snapshot data/v2/dili-raw --out data/v2/dili-prepared
"$PY" -m v2.cli benchmark --prepared data/v2/dili-prepared --out runs/v2/dili-baselines
```

If successful, run the remaining endpoints:

```bash
for d in bioavailability caco2 microsome; do
  "$PY" -m v2.cli fetch --dataset "$d" --out "data/v2/$d-raw" &&
  "$PY" -m v2.cli prepare --snapshot "data/v2/$d-raw" --out "data/v2/$d-prepared" &&
  "$PY" -m v2.cli benchmark --prepared "data/v2/$d-prepared" --out "runs/v2/$d-baselines" || break
done
```

If HTTP retrieval fails, download the CSV from the matching linked dataset card and use `fetch --dataset KEY --input /absolute/path/to/file.csv --out data/v2/KEY-raw`. Never substitute a different endpoint. Existing outputs are not overwritten; resume from the next missing step or use a new output path. If a split fails the class/scaffold check, stop and report the audit rather than selecting a seed based on performance.

## Foundation models

The combined benchmark reruns the same classical comparators on identical partitions, plus TabPFN-v2. Review official [classifier](https://huggingface.co/Prior-Labs/TabPFN-v2-clf) and [regressor](https://huggingface.co/Prior-Labs/TabPFN-v2-reg) terms and checkpoint access requirements. Use your existing working TabPFN environment. If missing, install the foundation extra. No fine-tuning; CPU inference with four estimators. Run DILI first and allow time for all three repetitions:

```bash
"$PY" -m v2.cli benchmark --prepared data/v2/dili-prepared --out runs/v2/dili-tabpfn2 --foundation tabpfn2
```

Then run regression and remaining classification:

```bash
for d in caco2 bioavailability microsome; do
  "$PY" -m v2.cli benchmark --prepared "data/v2/$d-prepared" \
    --out "runs/v2/$d-tabpfn2" --foundation tabpfn2 || break
done
```

Optional personal research-only TabPFN-3 classification (not required to complete the core V2 benchmark; review the noncommercial [terms](https://huggingface.co/Prior-Labs/tabpfn_3)):

```bash
"$PY" -m v2.cli benchmark --prepared data/v2/dili-prepared \
  --out runs/v2/dili-tabpfn3 --foundation tabpfn3 --accept-research-terms
```

## Protocol and interpretation

- Recognized RDKit sanitization/kekulization exceptions exclude the affected source rows without changing the molecular representation for valid molecules. The manifest records exclusion reasons and, for binary tasks, class counts. Unexpected exceptions still stop; inspect exclusions for potential selection bias. Tautomer enumeration limit warnings are not themselves exclusions; canonicalization may be incomplete. Existing results are preserved.
- Reuse V1 RDKit standardization, 12 molecular descriptors and 256 Morgan bits. Classification removes canonical molecules with contradictory labels. Regression uses the median across canonical molecule records; this may conceal assay heterogeneity, and stereochemistry loss can merge meaningful cases.
- Three predetermined repeat seeds (42, 43, 44). Classification uses shuffled stratified grouped five-fold partitions; regression uses two-stage scaffold group holdout. Approximate 60/20/20 by groups, not exact row proportions. No exact standardized molecule or scaffold within multiple splits of a repeat. No assumption that repeated test sets are independent. All acyclic molecules share a group. Same training subset for every model; cap 900 randomly sampled training molecules for laptop CPU comparability, no test-driven selection.
- Binary models: prevalence, logistic, RF, histogram gradient boosting and optional foundation classifier. Report AUROC, AP, Brier, log loss, signed probability error before and after validation-only logistic recalibration. Calibration is not guaranteed to improve test performance.
- Regression: mean, ridge, RF, histogram gradient boosting, optional foundation regressor. Report MAE, RMSE, R², signed error in source target scale. Validation-only absolute residual order statistic sets symmetric nominal 90% intervals. Exchangeability and coverage are not guaranteed under scaffold distribution shift.
- Report mean and sample SD over three repeats, and per-repeat 200-resample test-scaffold bootstrap intervals for raw AUROC or MAE, conditional on the models. These are not paired difference intervals or proof of statistical superiority. No pooling of overlapping test observations.
- Checkpoint provenance and package versions are recorded, but foundation pretraining overlap cannot be excluded. No independent prospective/assay-time validation, external validation, learning curves, or cross-endpoint transfer implemented yet.

## Return for verification

Send each endpoint's **metrics.json** from the combined TabPFN-v2 runs (and baseline metrics if useful). The report includes source and feature manifests, repeat-level metrics, model/checkpoint identifiers and prediction/partition hashes. Keep molecule-level predictions, partition CSVs, raw snapshots and model weights local. If further verification is needed, share aggregate audit only. See [completed results](../reports/V2_RESULTS.md).

## Research references

- Hollmann et al. (2025), [Accurate predictions on small data with a tabular foundation model](https://doi.org/10.1038/s41586-024-08328-6), Nature.
- Huang et al. (2021), [Therapeutics Data Commons](https://arxiv.org/abs/2102.09548), NeurIPS Datasets and Benchmarks.
- Wu et al. (2018), [MoleculeNet](https://arxiv.org/abs/1703.00564), Chemical Science.
- Angelopoulos and Bates (2023), [Conformal Prediction: A Gentle Introduction](https://arxiv.org/abs/2107.07511). Nominal coverage depends on exchangeability; scaffold shift is a limitation here.
