# Interview guide — verified V1 results and V2 research

**Project pitch:** A public-data research harness comparing zero-shot time-series foundation models against strong transparent baselines for hospital respiratory admission forecasting. I designed a reproducible rolling-origin protocol with first-publication data, local snapshot integrity, model revision tracking and per-series error/calibration diagnostics. An openFDA collector is a separate preparatory component for pharmaceutical supply research.

**Technical decisions to explain:**
- Why time-ordered folds, not random split? Preserve forecast-time availability; never use future labels in features or context.
- Why first-publication CDC data? Revised counts can introduce hindsight bias. However, actual release-time reconstruction and reporting-coverage adjustments remain pending.
- Why seasonal persistence and direct ridge? Cheap transparent comparators; a frontier model must earn its complexity.
- Why MASE and signed bias? Scale-adjusted errors complement count-scale MAE, and over/underforecast matters in operational planning. Coverage and width diagnose uncertainty.
- Why not forecast drug demand from shortage data? Current snapshot statuses are not a historical demand label; additional data and design are required.
- What are the main risks? Pretraining contamination, small number of seasons/origins, retrospective panel selection, reporting delays and distribution shift.

Verified talking point: on 192 paired retrospective forecast targets per model, Chronos-2 reduced MAE by 37.9% vs persistence (101.42 vs 163.24), achieved MASE 0.348 and 81.25% empirical coverage for nominal 80% intervals. Chronos-3-tiny had narrower intervals but poorer coverage. All V1 models underforecast on average; V2 TimesFM shows a small positive overall bias. This motivates temporal calibration, not a claim of deployment or universal model superiority. See [V1 report](../reports/V1_RESULTS.md) and [V2 protocol](../v2/README.md). Describe this as a personal research implementation, not a partnership with a pharmaceutical company or a clinical deployment.


## Final V2 interview evidence

**60-second pitch:** I built a reproducible healthcare forecasting research platform using 111 weeks of CDC first-published hospital respiratory admissions across 12 state/disease series. Using 14 rolling origins with distinct bias-fitting, interval-calibration and development benchmark stages, I compared three classical models and Amazon Chronos-2/3-tiny and Google TimesFM 2.5. Chronos-2 reduced MAE by 37.9% relative to persistence on 192 paired benchmark targets. Chronos-3-tiny calibration improved nominal 80% interval coverage from 69.27% to 82.81%, with a modest accuracy trade-off; TimesFM had the smallest aggregate signed bias. I investigated surge error and asymmetric cost trade-offs, audited snapshot/model revisions and independently checked all reported metrics. This was a retrospective personal research study, not clinical deployment.

**What did not work?** Pooled historical residual shifts degraded Chronos-2 MAE and worsened some classical and TimesFM forecasts. Calibration was not inherently beneficial under seasonal shifts. I report negative results and preserve raw comparators rather than cherry-pick.

**What would you deploy?** No deployment recommendation follows from this retrospective study. Chronos-2 was best on point metrics, raw Chronos-3-tiny q90 minimized the hypothetical 2:1 and 5:1 count-unit cost among tested actions. First freeze a policy and test prospective as-of forecasts, coverage, data drift and real operational cost assumptions.

## Resume-ready bullets (personal research project)

- Built a healthcare forecasting benchmark using 111 weeks of CDC NHSN data and 12 state/disease series, comparing three classical methods with Amazon Chronos-2/3-tiny and Google TimesFM 2.5 across 14 rolling origins.
- Achieved 37.9% lower MAE vs persistence using zero-shot Chronos-2 (MASE 0.348); improved Chronos-3-tiny nominal 80% interval coverage from 69.27% to 82.81% through temporal calibration, documenting accuracy trade-offs.
- Implemented hashed data snapshots, pinned checkpoint provenance, leakage-aware temporal splits, surge diagnostics and simulated asymmetric forecasting loss; independently verified forecast artifacts and metric calculations.

See [V2 results](../reports/V2_RESULTS.md). Prospective confirmation and true pharmaceutical demand prediction remain pending. An FDA snapshot collector is implemented but not a validated pharma forecasting model.
