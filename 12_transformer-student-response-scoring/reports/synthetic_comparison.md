# Held-out score comparison
Data mode: `SYNTHETIC`; N=96.
The evaluation-data fingerprint matches across both runs; verify training provenance as well.

| Metric | TF-IDF + Ridge | Transformer |
|---|---:|---:|
| qwk | 1.0000 | 0.9718 |
| mae | 0.0000 | 0.1458 |
| exact_agreement | 1.0000 | 0.8542 |
| adjacent_agreement | 1.0000 | 1.0000 |
| mean_signed_error | 0.0000 | -0.1458 |
| under_score_rate | 0.0000 | 0.1458 |
| over_score_rate | 0.0000 | 0.0000 |

## Subgroup metrics
Suppression thresholds and common score levels are recorded in each metrics JSON. These are descriptive comparisons, not evidence of fairness or validity.

### TF-IDF + Ridge
Common human score levels: [1]
| Group | N | QWK | MAE | Signed error | Score-standardized signed error |
|---|---:|---:|---:|---:|---:|
| demo-A | 36 | 1.0000 | 0.0000 | 0.0000 | 0.0000 |
| demo-B | 30 | 1.0000 | 0.0000 | 0.0000 | 0.0000 |
| demo-C | 30 | 1.0000 | 0.0000 | 0.0000 | 0.0000 |

### Transformer
Common human score levels: [1]
| Group | N | QWK | MAE | Signed error | Score-standardized signed error |
|---|---:|---:|---:|---:|---:|
| demo-A | 36 | 0.9794 | 0.1111 | -0.1111 | 0.0000 |
| demo-B | 30 | 0.9623 | 0.2000 | -0.2000 | 0.0000 |
| demo-C | 30 | 0.9710 | 0.1333 | -0.1333 | 0.0000 |

