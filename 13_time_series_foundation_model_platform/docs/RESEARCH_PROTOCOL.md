# V1 protocol — freeze before scoring

**Question:** Do general-purpose zero-shot forecasting models improve prediction of originally reported state-level respiratory admissions relative to fixed inexpensive methods?

1. Freeze one CDC historical snapshot. Record hash, date, selected jurisdiction/target panel and common week range. Inspect missingness, duplicates and reporting coverage before any score review. Default panel: CA, NY, TX, FL, flu/COVID/RSV. See data card for retrospective cohort limitation.
2. Use last 16 complete weeks as four contiguous, non-overlapping 4-week holdout blocks. Each block has an expanding history through the previous week. Earlier holdout labels become available as history in subsequent origins, reflecting the assumed weekly reporting schedule. Require at least 52 weeks for the first origin; at least 53 are required to compute seasonal scale.
3. Use only history in every model context. Ridge uses past lag features and labels within context with per-fit standardization. No tuning on holdout outcomes. Zero-shot Chronos models see only context; multiseries prediction may share observed context. Verify exact paired forecast keys. No measured future covariates.
4. Report point MAE (equal weights per forecast but large-count series can dominate), MASE (absolute error divided by mean absolute lag-52 differences computed on that origin's history), macro-series MASE, signed bias (prediction minus observed, positive is overforecast), q10–q90 inclusive coverage, interval width, averaged q10/q50/q90 pinball loss. Zero or unavailable seasonal scales are excluded from MASE and denominators recorded. Point-only models have null interval metrics. Every target and model is evaluated on the same truth rows. Report by model, series, horizon and origin. Timings are inference/fit+prediction only, exclude loading and data processing, not hardware-independent benchmarks.
5. Primary comparison: MAE and macro-series MASE against both naïve and ridge; also inspect intervals and signed bias. No prespecified superiority threshold or inferential test. Four folds are dependent and too few for strong claims; do not infer statistical significance. An additional untouched prospective period is required for confirmation.
6. Save raw source hashes, prepared panel hash, forecast hash, checkpoint commit SHA, software versions and protocol settings. Preserve local output and only publish verified aggregate results.

## V2 prespecified extensions (not implemented)
- Reconstruct actual release timing/as-of dates and reporting coverage; stress-test missingness and shifts.
- New prospective holdout, coverage and calibration by disease/state and horizon; bootstrap with dependence-aware blocks only when enough observations accumulate.
- Compare TimesFM, simple statistical seasonal models and additional baselines; compare point forecasts vs intervals fairly.
- For pharmacy operations obtain licensed or public data with actual demand/stockout or procurement labels and timestamp provenance. Keep FDA snapshot history separate; design shortage incidence/duration or status-change targets if supportable.
- Industry transfer: M5 retail benchmark and EIA public energy demand series, separate task and split, not healthcare validation.
