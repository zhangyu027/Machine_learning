# Project 13 — Healthcare and Pharmaceutical Forecasting Foundation Models

**V1 | Completed and artifact-verified. V2 | Retrospective calibration and cross-model comparison completed and artifact-verified.** A reproducible, public-data forecasting laboratory for healthcare operations and eventual pharmaceutical supply surveillance. This is a research portfolio project, not a hospital decision-support or drug procurement system.

## What is implemented

| Component | V1 implementation |
|---|---|
| Healthcare data | CDC NHSN first-published weekly hospital respiratory admissions (real public API) |
| Pharma data | openFDA drug shortage snapshot collector (real public API); no shortage forecast yet |
| Classical baselines | Last value, 52-week seasonal naive, direct multi-horizon regularized lag regression |
| Foundation models | Optional zero-shot Chronos-2 and Chronos-3-tiny, pinned checkpoint revision |
| Backtesting | Four rolling origins, four weeks each, common state/disease targets; no future labels in training context |
| Evaluation | MAE, MASE, signed bias, 80% interval coverage/width, pinball loss, per-series/fold/horizon metrics |
| Reproducibility | Snapshot hashes, model revisions, package versions, forecast rows kept locally |
| Verification | Automated synthetic unit/integration tests; no synthetic model performance claimed |

Default cohort: California, New York, Texas, Florida × influenza, COVID-19, RSV admissions. Study endpoints are **reported aggregate counts**, not prescriptions, patient outcomes, pharmacy sales, or measured drug demand. The verified V1 panel contains 111 weeks (2024-11-09 to 2026-12-19), 12 series and 192 held-out forecasts per model. See [data card](DATA_CARD.md) and [research protocol](docs/RESEARCH_PROTOCOL.md).

## Architecture

```mermaid
flowchart LR
    A[CDC first-publication API] --> B[Local hashed snapshot]
    B --> C[Weekly panel and data audit]
    C --> D[Rolling-origin splits]
    D --> E[Naive / seasonal / ridge]
    D --> F[Chronos 2 / 3 tiny]
    E --> G[Paired forecasts and metrics]
    F --> G
    H[openFDA shortages API] --> I[Timestamped snapshots]
    I -. future longitudinal study .-> J[Pharmaceutical supply monitoring]
```

## Run on macOS (Apple Silicon or Intel)

Use a separate Python 3.11 environment. The commands deliberately use **conda run** rather than activating an environment; a previously activated .venv will not determine the interpreter. From your repository root with a clean working tree:

```bash
git pull --ff-only origin main
cd 13_time_series_foundation_model_platform
conda create -n healthcare_forecast python=3.11 -y
conda run -n healthcare_forecast python --version
conda run -n healthcare_forecast python -m pip install -e .
conda run -n healthcare_forecast python -m unittest discover -s tests -v
```

### Step 1 — Real CDC snapshot

```bash
conda run --no-capture-output -n healthcare_forecast python -m forecasting13.cli fetch-cdc --out data/cdc-initial
```

This uses the historical, first-published dataset, not the revised latest-vintage dataset. Inspect the printed API columns, row count and checksum. No credentials normally required; institutional network restrictions/limits may apply.

### Step 2 — Baseline benchmark

```bash
conda run --no-capture-output -n healthcare_forecast python -m forecasting13.cli benchmark \
  --snapshot data/cdc-initial --out runs/cdc-baselines
cat runs/cdc-baselines/metrics.json
```

If field names, state codes, internal missing weeks or insufficient history cause an error, stop and inspect the source. Do not quietly impute or change the study to obtain a better score. The default requires 68 common observed weeks (52 context + 16 holdout). A different protocol requires explicit documentation. The command prints progress by fold and refuses to overwrite existing output.

### Step 3 — Foundation-model comparison

After the baseline completes:

```bash
conda run -n healthcare_forecast python -m pip install -e '.[foundation]'
conda run --no-capture-output -n healthcare_forecast python -m forecasting13.cli benchmark \
  --snapshot data/cdc-initial --out runs/cdc-chronos \
  --foundation chronos2 chronos3 --device cpu
cat runs/cdc-chronos/metrics.json
```

This runs all three baselines again on the same panel plus the two zero-shot models. Internet access to Hugging Face and sufficient disk space for model downloads are required. CPU is the initial portable path; MPS/CUDA are optional experimental device choices, not verified here. Chronos-3-tiny is selected to keep local inference practical. No fine-tuning or training from scratch is required for the foundation models in V1. V1 checkpoints and API calls completed on the user’s Mac; attached artifacts were independently checked. V2 Chronos and TimesFM runs are complete. If either checkpoint fails to load, run one at a time in separate fresh output folders and report the error before changing dependencies.

For reproducibility, use the recorded revisions in the metrics JSON via --chronos2-revision and --chronos3-revision on subsequent runs. Keep the same input snapshot and cohort.

### Step 4 — Pharmaceutical data collection (optional now)

```bash
conda run --no-capture-output -n healthcare_forecast python -m forecasting13.cli fetch-fda \
  --out data/fda-$(date +%Y%m%d-%H%M%S)
```

Repeat with a fresh directory at a fixed weekly cadence. A current openFDA snapshot is not a retrospectively valid history. No model is fitted to shortage records in V1. See [data card](DATA_CARD.md).

## Local output and next steps

Each benchmark writes prepared_series.csv, forecast_rows.csv, and metrics.json under runs/. Each source snapshot writes local JSON and a manifest. The project ignores data/, runs/, environment files, and Python caches. Never commit full data, weights or secrets. Share the aggregate metrics.json for review; do not share sensitive data. See the [verified V1 results](reports/V1_RESULTS.md), [V2 verified results](reports/V2_RESULTS.md), [V2 instructions](v2/README.md) and original [results template](reports/RESULTS_TEMPLATE.md).

| Version | Milestone | Status |
|---|---|---|
| V1 | CDC benchmark + Chronos zero-shot + FDA snapshot | Completed; artifact verification passed |
| V2 | Calibration, distribution shift diagnostics, illustrative decision costs and optional TimesFM | Completed; artifacts verified; prospective confirmation pending |
| V3 | Industry transfer benchmarks (M5 retail, public EIA series); FDA longitudinal surveillance when available | Planned |
| V4 | Operational cost simulation, reproducibility and model monitoring | Planned |

## Research grounding

- Ansari et al. (2024), [Chronos: Learning the Language of Time Series](https://arxiv.org/abs/2403.07815).
- [Chronos-2: From Univariate to Universal Forecasting](https://arxiv.org/abs/2510.15821); [official checkpoint](https://huggingface.co/amazon/chronos-2).
- [Chronos-3 model card](https://huggingface.co/amazon/chronos-3-base); [tiny checkpoint](https://huggingface.co/amazon/chronos-3-tiny).
- [GIFT-Eval: A Benchmark for General Time Series Forecasting Model Evaluation](https://arxiv.org/abs/2410.10393).
- Das et al., [A decoder-only foundation model for time-series forecasting (TimesFM)](https://arxiv.org/abs/2310.10688) (V2 comparator).
- Makridakis et al., [M5 accuracy competition](https://doi.org/10.1016/j.ijforecast.2021.11.013) (future industry transfer benchmark).

Official source documentation: [CDC historical NHSN HRD](https://data.cdc.gov/Public-Health-Surveillance/Weekly-Hospital-Respiratory-Data-HRD-Metrics-by-Ju/rhwp-grxi), [openFDA drug shortage API](https://open.fda.gov/apis/drug/drugshortages/). Scientific references inform the implementation; this is not an official CDC/FDA or pharmaceutical-company collaboration.

## Version 2

Start with [V2 calibration and validation instructions](v2/README.md). Keep V1 source and local artifacts. The same V1 benchmark is a development comparison, not a new independent test. Prospective confirmation is planned.

### V2 results at a glance

Chronos-2 remains the best point forecast (MAE 101.42; MASE 0.3480). TimesFM 2.5 has the lowest absolute aggregate signed bias (+6.10; 89.06% coverage). Chronos-3-tiny calibration improves coverage from 69.27% to 82.81% while MAE increases from 110.32 to 112.78. Calibration is not universally beneficial. See [verified V2 report](reports/V2_RESULTS.md) for the paired comparisons, uncertainty, hypothetical costs and limitations.
