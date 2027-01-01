# V2 development results — verified classical and foundation models

The development reviewer ran the baseline-only V2 pipeline using the supplied full real CDC snapshot (verified V1 raw/panel hashes). This is the same previously seen benchmark, not an independent test. The original baseline results matched V1. Six synthetic calibration tests passed; no synthetic accuracy is claimed.

| Model | MAE raw → calibrated | MASE raw → calibrated | Signed bias raw → calibrated |
|---|---:|---:|---:|
| Persistence | 163.24 → 154.92 | 0.6076 → 0.6473 | -134.57 → -104.32 |
| Ridge | 194.97 → 210.73 | 0.6541 → 0.7328 | -150.61 → -107.62 |
| Seasonal naive | 313.68 → 431.32 | 0.9329 → 1.3966 | -229.41 → -391.56 |

Persistence 80% coverage remains 77.60% while width increases from 444.30 to 478.03. Calibration is not automatically an improvement and the seasonal correction worsened both accuracy and bias. These findings are exploratory and must not be used to retune on this benchmark then claim independent validation.

The initial development review preceded the completed foundation runs below. No pharma demand result.

## Final verified Chronos and TimesFM comparison (2027-01-01)

All three foundation checkpoints completed on the user's Mac; both V2 artifact sets were independently checked. The original baseline-only development run above is retained. This is the final retrospective experiment, not independent prospective validation.

- Same CDC raw and prepared-panel hashes as V1 (see V1_RESULTS.md), same 12 series and 111 weeks.
- Bias-fitting origins: 2025-11-22 through 2026-03-14; interval-fitting origins: 2026-04-11 through 2026-08-01; benchmark origins: 2026-08-29 through 2026-11-21. Each origin forecasts four weeks, 20 bias and 20 interval residuals per series for interval models; 192 paired benchmark observations per model/variant.
- Chronos all forecasts 3,360 rows; benchmark 1,920 rows. TimesFM all forecasts 2,688 rows; benchmark 1,536 rows. Each run includes shared baselines; do not add the counts as independent observations.
- Chronos all-forecast SHA256 997f952527bfec817f0ead7117d195b886036a6d12c3401f734a7ebb1a98411a; benchmark SHA256 46eab81f7ef60dd1b828ed851250d084f1e4a79d761c2614e81839303d1e773d.
- TimesFM all-forecast SHA256 407f4cd40409ddce99305f2f234540207beae115f54bbb97487694588c5d1368; benchmark SHA256 b7b294c43f358f509df2aefc6c1b0589f5bed72838cc5d12defcd6a5773e2e76.
- Independently reproduced calibrated rows, correction rules, overall/fold/horizon/series metrics, stress summaries and hypothetical cost summaries from both runs. Chronos V2 raw forecasts match V1 across 960 paired rows (point, quantiles, truth, scale). Shared baseline forecasts match across Chronos and TimesFM all 14 folds (2,016 rows).
- Both runs record Python 3.11.18, numpy 2.4.6, pandas 2.3.3, scikit-learn 1.9.1, torch 2.16.0, huggingface-hub 2.9.0. Chronos package 3.0.0, transformers 5.27.1; TimesFM package 3.0.2 in a separate environment. Chronos-2 and Chronos-3-tiny revisions match V1. TimesFM 2.5 200M PyTorch checkpoint google/timesfm-2.5-200m-pytorch revision 1d952420fba87f3c6dee4f240de0f1a0fbc790e3. TimesFM device recorded as auto-native CPU on Mac expected, not independently instrumented. No independent checkpoint execution by reviewer.

| Model | MAE | MASE | Signed bias | Coverage 80% | Width | Pinball |
|---|---:|---:|---:|---:|---:|---:|
| Chronos-2 | 101.42 | 0.3480 | -50.47 | 81.25% | 448.08 | 36.34 |
| Chronos-2 calibrated | 124.92 | 0.4480 | -68.30 | 85.42% | 519.00 | 42.67 |
| Chronos-3-tiny | 110.32 | 0.3838 | -78.74 | 69.27% | 297.42 | 35.24 |
| Chronos-3-tiny calibrated | 112.78 | 0.4533 | -56.03 | 82.81% | 379.93 | 34.96 |
| TimesFM 2.5 | 111.31 | 0.3805 | +6.10 | 89.06% | 491.92 | 38.32 |
| TimesFM 2.5 calibrated | 126.17 | 0.4449 | +6.81 | 87.50% | 549.86 | 42.18 |

The raw Chronos-2 model has the lowest MAE and MASE and raw coverage closest to 80%; TimesFM has the smallest absolute aggregate signed bias, but positive and negative errors can cancel. The calibrated Chronos-3-tiny model has the lowest pinball loss in this comparison, and its coverage improves by 13.54 percentage points with a wider interval and slightly worse MAE. Calibration worsens Chronos-2 and TimesFM point performance and pinball loss; TimesFM coverage decreases even as mean interval width grows because the adjustment also shifts the center. Higher coverage alone does not demonstrate better calibration, and overcoverage can reflect wide intervals.

### Surge and operational-risk diagnostics

For the 64 outcome-defined surge observations, uncalibrated Chronos-2 MAE 179.41, signed bias -95.81; Chronos-3-tiny MAE 203.80, bias -166.73; TimesFM MAE 220.60, bias +73.76. Calibrated TimesFM surge MAE 217.50, signed bias +52.89, coverage 79.69%; its overall accuracy deteriorates. Surge status is a retrospective stratum, not a predicted clinical event.

Under hypothetical 5:1 under/overforecast linear loss, raw Chronos-3-tiny q90 has the lowest mean cost among evaluated model/action combinations (210.78 cost units), versus raw TimesFM point 321.72 and raw Chronos-2 point 405.22. The same Chronos-3-tiny q90 action has lowest mean cost at 2:1 (155.40). These are illustrative count-unit losses, not dollars, actual capacity decisions or measured hospital savings. No optimized action was prospectively evaluated.

### Final scope and limitations

V1/V2 retrospective research and artifact verification complete. Independent prospective confirmation, exact report availability audit, reporting-coverage adjustment, real pharmacy demand labels and FDA longitudinal forecasting remain future work. Pretraining contamination cannot be excluded. Small, temporally dependent benchmark gives descriptive results only. Preserve both V1 and V2 results and do not re-tune on this benchmark then claim unseen validation.
