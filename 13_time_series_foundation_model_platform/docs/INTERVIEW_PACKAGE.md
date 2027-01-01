# Interview guide — implementation status

**Project pitch:** A public-data research harness comparing zero-shot time-series foundation models against strong transparent baselines for hospital respiratory admission forecasting. I designed a reproducible rolling-origin protocol with first-publication data, local snapshot integrity, model revision tracking and per-series error/calibration diagnostics. An openFDA collector is a separate preparatory component for pharmaceutical supply research.

**Technical decisions to explain:**
- Why time-ordered folds, not random split? Preserve forecast-time availability; never use future labels in features or context.
- Why first-publication CDC data? Revised counts can introduce hindsight bias. However, actual release-time reconstruction and reporting-coverage adjustments remain pending.
- Why seasonal persistence and direct ridge? Cheap transparent comparators; a frontier model must earn its complexity.
- Why MASE and signed bias? Scale-adjusted errors complement count-scale MAE, and over/underforecast matters in operational planning. Coverage and width diagnose uncertainty.
- Why not forecast drug demand from shortage data? Current snapshot statuses are not a historical demand label; additional data and design are required.
- What are the main risks? Pretraining contamination, small number of seasons/origins, retrospective panel selection, reporting delays and distribution shift.

Do not quote numerical gains until real benchmarking and provenance review are complete. Describe this as a personal research implementation, not a partnership with a pharmaceutical company or a clinical deployment.
