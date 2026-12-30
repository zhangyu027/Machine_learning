# V3 interview preparation | educational AI and psychometrics

## 60-second project narrative

I developed and executed an AI-assisted educational measurement research prototype comparing TF-IDF/Ridge, a fixed linguistic Ridge comparator, and fine-tuned BERT. With 9,355 training essays and validation-based checkpoint selection, BERT achieved internal QWK 0.8347; I then reused the saved checkpoints for psychometric evaluation. The separate-release overlap safeguard identified two overlapping records; I excluded them before evaluating 10,400 essays, yielding QWK 0.8294 (95% CI 0.8237–0.8358), 18.56% lower MAE than TF-IDF, and 97.97% adjacent agreement. But the model over-scored on average and had a conditional ELL residual gap of −0.2620 points across supported prompt-score cells. I documented these limitations rather than claiming operational fairness.

## Architecture

```mermaid
flowchart TD
  A[Local PERSUADE training release] --> B[Normalize and grouped split]
  B --> C[Train: TF-IDF / linguistic Ridge / BERT]
  B --> D[Validation: select BERT checkpoint]
  C --> D
  C --> E[Frozen models]
  D --> E
  B --> F[Internal held-out test]
  G[Separate PERSUADE test release] --> H[ID / exact-text audit; exclude 2]
  F --> I[Internal fingerprint and metric parity]
  E --> I
  I --> J[Screened external inference]
  H --> J
  E --> J
  J --> K[Aggregate agreement / paired bootstrap / ELL and length diagnostics]
  I --> K
```

This diagram is conceptual: only BERT used validation-based model selection; the other baselines use fixed hyperparameters.

## Interview questions

1. **Why QWK rather than accuracy alone?** It accounts for chance agreement and ordinal severity; MAE, adjacent/exact agreement, distributions and residuals complement it. QWK varies with score prevalence.
2. **What is your strongest evidence of generalization?** Frozen checkpoints produced 0.8347 internal and 0.8294 on the screened separate-release test, with no retraining. Same corpus family; not an independent assessment or formal equivalence test.
3. **How did you prevent data leakage?** Split-group checks, normalized text hashes/ID screening, internal fingerprint/metric parity. Two external records excluded before inference. Unknown writers and near-duplicates remain possible; hash matching does not prove historical training provenance.
4. **Why the linguistic baseline?** It isolates simple surface-feature proxies versus TF-IDF n-grams/contextual encoders. It is transparent, not an e-rater clone; it has lower mean bias but poorer subgroup performance in some cases.
5. **Is BERT fair to ELLs?** No certification. External ELL Yes QWK improved from 0.6120 to 0.7566, but the ELL Yes−No conditional residual gap was −0.2620, greater in magnitude than TF-IDF. Unadjusted ELL signed error is positive, so distinguish these measures.
6. **What do the confidence intervals mean?** 1,000 paired resamples of existing split groups, conditional on fixed fitted models. All groups in these reports have essay-level cluster identities; this cannot address unknown shared writer dependency or retraining variance. No direct BERT-versus-linguistic interval.
7. **What about long essays?** 33.82% of external essays exceeded 512 tokens; their BERT MAE was 0.5166 vs 0.3288 for non-truncated. This is descriptive, not causal; plan a new held-out comparison with longer-context or chunked approaches.
8. **What would ETS require beyond this?** Construct alignment, human-human reliability, independent criterion measures, subgroup and accessibility evidence, test-form replication, consequence review and governance. ETS literature informs the design but does not endorse this model.

## Résumé-ready project bullets (adapt to accurately reflect your role)

**Transformer-Based Automated Essay Scoring and Psychometric Evaluation — Python, PyTorch, Hugging Face, scikit-learn**

- Developed and locally executed an AI-assisted automated essay-scoring research pipeline using BERT and statistical baselines; achieved QWK 0.8347 on 3,119 internal held-out essays and 0.8294 on 10,400 screened separate-release essays.
- Implemented reproducibility and leakage safeguards (SHA-256 fingerprints, checkpoint metric parity, ID/exact-text overlap screening), along with 1,000 paired bootstrap replicates and subgroup/length diagnostics; reduced external MAE by 18.56% relative to TF-IDF/Ridge.
- Evaluated ELL subgroup agreement, conditional residual gaps and 512-token truncation effects; documented limitations and proposed follow-up research without asserting operational validity or fairness certification.

These bullets are portfolio wording suggestions, not an edited personal résumé. Keep project distinct from employer work, and describe AI assistance and your actual contribution honestly. See [empirical results](../reports/V3_PSYCHOMETRIC_RESULTS.md).
