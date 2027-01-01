# V2 development results — classical path checked, foundation evaluation pending

The development reviewer ran the baseline-only V2 pipeline using the supplied full real CDC snapshot (verified V1 raw/panel hashes). This is the same previously seen benchmark, not an independent test. The original baseline results matched V1. Six synthetic calibration tests passed; no synthetic accuracy is claimed.

| Model | MAE raw → calibrated | MASE raw → calibrated | Signed bias raw → calibrated |
|---|---:|---:|---:|
| Persistence | 163.24 → 154.92 | 0.6076 → 0.6473 | -134.57 → -104.32 |
| Ridge | 194.97 → 210.73 | 0.6541 → 0.7328 | -150.61 → -107.62 |
| Seasonal naive | 313.68 → 431.32 | 0.9329 → 1.3966 | -229.41 → -391.56 |

Persistence 80% coverage remains 77.60% while width increases from 444.30 to 478.03. Calibration is not automatically an improvement and the seasonal correction worsened both accuracy and bias. These findings are exploratory and must not be used to retune on this benchmark then claim independent validation.

Pending: paired Chronos-2/3 and optional TimesFM results from user local inference, per-series/horizon/surge/cost review and prospective confirmation. No pharma demand result.
