# V2 — Calibration, distribution shift and decision intelligence

V1 remains unchanged. V2 is an additive retrospective development study; it does not relabel the V1 benchmark as an independent test.

## Fixed protocol

Use the original verified CDC snapshot (both raw and prepared hash must match). The final 16 weeks are the original V1 benchmark. Fourteen expanding rolling origins, each four weeks, are partitioned as follows:

| Stage | Origins | Purpose |
|---|---|---|
| Bias fit | 1–5 | 20 errors per series/model; median observed-minus-predicted additive correction, nonnegative forecasts |
| Interval fit | 6–10 | 20 shifted interval residuals per interval model/series; finite-sample-rank nonnegative expansion at nominal 80% |
| Development benchmark | 11–14 | Same 192 target keys as V1; frozen correction and expansion |

Calibration pools horizons within each series (limited sample size). Intervals use the nonnegative maximum of lower-bound excess and upper-bound excess, ranked ceil((n+1)*0.8); only expansion, no shrinkage. This is conformal-inspired split calibration, not a guarantee: errors are serially dependent, exchangeability is not established, and seasonal distribution shift is likely. Point-only baselines receive bias correction but no interval. Quantile median is the point of comparison. Every model is evaluated raw and calibrated; report all results even when calibration makes things worse.

Surge diagnostic: observed target above the 75th percentile of pre-benchmark observed values for that series. This is a retrospective outcome stratum, not a deployable surge classifier. Cost sensitivity: hypothetical linear count-unit loss with underforecast cost 2× and 5× overforecast cost; compare median/persistence point and upper q90 where available, not hospital cost estimates or recommendations. Calibrated model timings inherit source forecast timings and do not measure calibration overhead.

Google [TimesFM 2.5 200M](https://huggingface.co/google/timesfm-2.5-200m-pytorch) is optional (separate install, fixed model revision recorded); official [API documentation](https://github.com/google-research/timesfm/blob/master/timesfm-forecasting/references/api_reference.md). Chronos checkpoints are pinned to V1 revisions. No new model fine-tuning.

## Run on your Mac

From the project directory, retain data/cdc-initial and all V1 runs. Use explicit interpreter because V1 baseline initially selected the wrong Python.

```bash
/opt/anaconda3/envs/healthcare_forecast/bin/python --version
/opt/anaconda3/envs/healthcare_forecast/bin/python -m unittest discover -s tests -v
/opt/anaconda3/envs/healthcare_forecast/bin/python -m v2.validate \
  --snapshot data/cdc-initial --out runs/cdc-v2-chronos \
  --foundation chronos2 chronos3
```

No repeat data download. Baseline-only smoke/integration command: omit --foundation and select a new output directory. The development reviewer ran this baseline path on the actual supplied snapshot; both Chronos and TimesFM inference have now completed on the user’s Mac. See [verified results](../reports/V2_RESULTS.md).

Optional TimesFM comparator: use a separate Python 3.11 environment to avoid changing working Chronos dependencies.

```bash
conda create -n healthcare_timesfm python=3.11 -y
/opt/anaconda3/envs/healthcare_timesfm/bin/python -m pip install -e .
/opt/anaconda3/envs/healthcare_timesfm/bin/python -m pip install 'timesfm[torch]>=2,<4'
/opt/anaconda3/envs/healthcare_timesfm/bin/python -m v2.validate \
  --snapshot data/cdc-initial --out runs/cdc-v2-timesfm --foundation timesfm
```

TimesFM adapter follows documented 2.5 quantile API; user-run installation and real checkpoint inference succeeded with timesfm 3.0.2, recorded in the report. If it cannot load, preserve existing results and send error. Compare on matching benchmark keys; runtime not comparable across environments.

Upload only aggregate metrics JSON for both completed runs; other artifacts stay local. The metrics report includes all rules, raw and calibrated summaries, stress strata, illustrative costs, provenance and checksums.

## Prospective confirmation (not implemented)
After retrospective diagnostics, freeze a chosen model, revision, rule, code and forecast issuance time before outcomes become available. Archive an as-of CDC snapshot and prediction file for each future origin, before the target's actual release, including precise release timing; score initial reports only after publication. Do not tune on that prospective holdout. Reconstruct coverage, report changes and censoring and collect enough independent origins before making robustness claims. No operational deployment.
