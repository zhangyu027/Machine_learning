# V1 — Verified retrospective CDC forecasting results

**Status: completed real-data benchmark; artifact verification passed.** User-run experiment on 2027-01-01, reviewed using the supplied raw snapshot, manifest, two prepared panels, two forecast CSVs and both metrics files. No raw data or model weights are committed.

## Provenance and verification
- CDC NHSN historical first-publication endpoint rhwp-grxi; 7,347 raw jurisdiction-week records downloaded 2027-01-01 19:28:51 UTC.
- SHA256 raw: 5a1c6a1b8a3b5faf33ffd9afcbdafb0c7ef7fc3f4d78152cb256fdead476ef1f.
- Identical prepared panel SHA256 in both runs: 4cdcbd3a67bfc15e5a1666c41ee9204d3f2ab2e8dc22c2318e41063644794ff9.
- Two forecast hashes match their respective manifests: baseline c13585f792fbbfdf3fecbda26ed40dc10d0ad22ac96525caabd8ad761598132b; combined 0b141e98061732548f2634403fae1a69fdee2043b356fba9383afc86927aa014.
- Both forecast tables have identical shared baseline keys, truths and point predictions. All non-runtime reported overall, series, horizon and fold metrics independently recomputed from supplied CSVs and matched. Combined run uses 960 forecast rows (192/model); baseline-only run 576.
- Twelve series (CA, NY, TX, FL × flu, COVID-19, RSV), 111 contiguous weeks, 2024-11-09 to 2026-12-19; 1,332 prepared rows; 0 excluded edge rows. Four origins 2026-08-29, 09-26, 10-24, 11-21; four weeks per origin; 192 paired targets/model.
- Combined benchmark CPU, Python 3.11.18, chronos-forecasting 3.0.0, torch 2.16.0, sklearn 1.9.1, pandas 2.3.3, numpy 2.4.6, transformers 5.27.1, huggingface-hub 2.9.0.
- Baseline-only environment differed: Python 3.13.11 (outside declared project range), sklearn 1.8.0. Results matched; use combined Python 3.11 run as primary, not mixed-environment performance comparison.
- Chronos-2 revision 915ec4364a8c2ad819c5cbfaf17fb092943969b0; Chronos-3-tiny revision 54f1ce6f9b179e4d276c025ba91ccb17c93df235. Recorded revisions and successful user-run saved model inference, not independent checkpoint execution by reviewer.

## Primary comparison

| Model | N | MAE | MASE | Signed bias | 80% coverage | Width | Pinball |
|---|---:|---:|---:|---:|---:|---:|---:|
| Persistence | 192 | 163.245 | 0.60760 | -134.568 | 77.60% | 444.303 | 50.224 |
| Seasonal naive | 192 | 313.682 | 0.93293 | -229.411 | — | — | — |
| Direct ridge | 192 | 194.975 | 0.65405 | -150.612 | — | — | — |
| Chronos-2 | 192 | 101.425 | 0.34803 | -50.474 | 81.25% | 448.079 | 36.341 |
| Chronos-3-tiny | 192 | 110.323 | 0.38376 | -78.740 | 69.27% | 297.417 | 35.244 |

Chronos-2 reduces MAE 37.87% vs persistence on these observations; both pretrained models improve MAE/MASE against all three baselines. Chronos-3-tiny has lower mean quantile pinball loss and narrower intervals despite lower coverage. No conclusion about other Chronos-3 checkpoints or universal superiority.

Every model has negative average signed bias. Texas influenza: Chronos-2 signed bias -207.76, coverage 75%; Chronos-3-tiny signed bias -281.81, coverage 37.5%. These subgroup estimates contain only 16 observations per model/series; they motivate calibration but do not establish statistical significance. Timings exclude model loading and are not reliable cross-hardware comparisons.

## Limitations and next step
Observed counts are initial reports, not eventual revised truth or drug demand. The exact report release timestamp is not reconstructed, the complete panel is retrospectively selected, reporting coverage is unadjusted, and pretraining overlap with public data is not independently ruled out. Four dependent origins do not support generalizable inference or deployment. FDA collection remains separate; no pharmaceutical forecasting has been performed. V2 uses older calibration windows and the same, now-seen, V1 benchmark for development; new prospectively archived forecasts and outcomes are needed for confirmation.
