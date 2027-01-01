# Model card: Project 13 V1

**Status:** V1 real-data evaluation and user-run checkpoint inference completed; artifact verification passed. V2 retrospective calibration and TimesFM comparison completed; artifact verification passed. Prospective confirmation pending.

## Models
- Persistence (last report), seasonal persistence (lag 52), fixed ridge regression (lags 1,2,4,8,13; alpha 10; independent direct horizon fits; train-only standardization).
- [Amazon Chronos-2](https://huggingface.co/amazon/chronos-2) and [Chronos-3-tiny](https://huggingface.co/amazon/chronos-3-tiny) pretrained zero-shot checkpoints; local inference only. No project-specific fine-tuning. Each revision is resolved and recorded, or explicitly supplied.
- Foundation forecast point is q50. The central interval is q10–q90. Negative forecasts clipped to zero; no integer rounding. Persistence interval uses historical horizon-specific differences with bounds widened if necessary to contain its point forecast. The other two baselines report points only.

## Intended and excluded uses
Research comparison of 1–4 week forecasts of reported jurisdiction-level respiratory hospital admissions. Not clinical decision support, procurement recommendations, facility staffing plans, patient-level risk predictions, or a drug-demand model. FDA integration collects snapshots only. No model is deployed.

## Evaluation and limitations
The [V1 results](reports/V1_RESULTS.md) document verified 192-row/model evaluation. Chronos-2 MAE 101.425, MASE 0.34803, signed bias -50.474 and 81.25% coverage; Chronos-3-tiny MAE 110.323, coverage 69.27%. Results are paired by rolling origin, state/disease, timestamp and horizon. Pretraining data provenance is not independently audited; public CDC history may overlap model pretraining, making this a retrospective zero-shot comparison rather than a guaranteed unseen external benchmark. First-published data limit revisions but exact publication timestamps are not reconstructed. Context is restricted by reporting week, not actual release timestamp. The first forecast week may already be underway at release.

Report errors and interval coverage by series, horizon and fold; examine systematic signed bias, unequal volumes, seasonal changes and reporting coverage. Central intervals are not guarantees of calibrated coverage, and four origins do not establish statistical significance. Model selection based on this test requires new prospective validation. Device-specific compatibility, cost and stability beyond CPU are pending. See [V2 protocol](v2/README.md) for temporal bias correction, interval calibration and prospective confirmation limitations.

V2 adds Google TimesFM 2.5 200M (PyTorch revision 1d952420fba87f3c6dee4f240de0f1a0fbc790e3) and per-model/series temporal bias and interval calibration. [V2 results](reports/V2_RESULTS.md): raw TimesFM MAE 111.31, MASE 0.3805, bias +6.10, coverage 89.06%; calibrated Chronos-3-tiny coverage 82.81% vs 69.27% raw with slightly higher MAE. No single model wins all metrics. Simulated count-unit costs must not be construed as measured savings or clinical recommendations.
