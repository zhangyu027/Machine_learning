# Model card: Project 13 V1

**Status:** implementation tested with synthetic fixtures; real-data evaluation and saved/load checkpoint inference pending.

## Models
- Persistence (last report), seasonal persistence (lag 52), fixed ridge regression (lags 1,2,4,8,13; alpha 10; independent direct horizon fits; train-only standardization).
- [Amazon Chronos-2](https://huggingface.co/amazon/chronos-2) and [Chronos-3-tiny](https://huggingface.co/amazon/chronos-3-tiny) pretrained zero-shot checkpoints; local inference only. No project-specific fine-tuning. Each revision is resolved and recorded, or explicitly supplied.
- Foundation forecast point is q50. The central interval is q10–q90. Negative forecasts clipped to zero; no integer rounding. Persistence interval uses historical horizon-specific differences with bounds widened if necessary to contain its point forecast. The other two baselines report points only.

## Intended and excluded uses
Research comparison of 1–4 week forecasts of reported jurisdiction-level respiratory hospital admissions. Not clinical decision support, procurement recommendations, facility staffing plans, patient-level risk predictions, or a drug-demand model. FDA integration collects snapshots only. No model is deployed.

## Evaluation and limitations
No real scores are available yet. Results are paired by rolling origin, state/disease, timestamp and horizon. Pretraining data provenance is not independently audited; public CDC history may overlap model pretraining, making this a retrospective zero-shot comparison rather than a guaranteed unseen external benchmark. First-published data limit revisions but exact publication timestamps are not reconstructed. Context is restricted by reporting week, not actual release timestamp. The first forecast week may already be underway at release.

Report errors and interval coverage by series, horizon and fold; examine systematic signed bias, unequal volumes, seasonal changes and reporting coverage. Central intervals are not guarantees of calibrated coverage, and four origins do not establish statistical significance. Model selection based on this test requires new prospective validation. Device-specific compatibility, cost and stability beyond CPU are pending. The model card will be updated after actual runs.
