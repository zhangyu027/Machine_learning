# Project 13 — V1 results (pending)

No real benchmark has yet been run in the development environment. Do not populate with synthetic fixture scores.

## Provenance checklist
- [ ] Live CDC source fields verified; completeness, coverage and panel audit reviewed.
- [ ] Frozen snapshot SHA256 and retrieval timestamp recorded.
- [ ] Prepared panel hashes match across runs.
- [ ] Same state/disease cohort, origins, horizons, and forecast/observed row keys verified.
- [ ] Checkpoint IDs/revisions, package versions and device recorded.
- [ ] Real inference completed for each foundation checkpoint.
- [ ] FDA snapshot collected separately if desired; no pharma forecast claimed.

| Model | Forecast rows | MAE | MASE | Macro-series MASE | Bias | 80% coverage | Interval width | Pinball |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Persistence | Pending | — | — | — | — | — | — | — |
| Seasonal persistence | Pending | — | — | — | — | N/A | N/A | N/A |
| Direct ridge | Pending | — | — | — | — | N/A | N/A | N/A |
| Chronos-2 | Pending | — | — | — | — | — | — | — |
| Chronos-3-tiny | Pending | — | — | — | — | — | — | — |

Interpret results by state/disease, horizon and fold. Discuss pretraining provenance, first-publication target vs revised truth, lack of operational validation and uncertainty. If a foundation model is worse than a baseline, report that honestly. No results should be described as pharmaceutical demand or shortage prediction.
