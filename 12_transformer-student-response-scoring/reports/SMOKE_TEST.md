# Synthetic software smoke test

Status: **passed locally** — six unit tests and baseline train/evaluate/inference completed.

Environment: Python 3.12.16, scikit-learn 1.8.0, pandas 2.2.3, NumPy 2.3.5.

Generated 480 fictional examples; grouped split: 288 train, 96 validation, 96 test.
Validation QWK: 1.0; test QWK: 1.0; test MAE: 0.0; exact agreement: 1.0.

**These perfect synthetic scores are expected from artificial rubric-correlated wording and are not evidence of accuracy, generalization, validity, human agreement, or fairness on real data.** The synthetic groups are arbitrary fictional labels. No real student data was used.

The transformer module was syntax-checked only. PyTorch and Transformers were not installed in the execution environment, so pretrained weights were not fetched and BERT training/inference were not run. Docker build and hosted GitHub Actions have not been executed. Real dataset acquisition, field mapping and model evaluation remain pending.
