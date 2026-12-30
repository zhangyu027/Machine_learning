# V3 empirical research report | ETS-informed psychometric validation

**Completed December 30, 2026.** Independent, AI-assisted educational measurement portfolio research, executed locally by the project author. Not an ETS product, e-rater implementation, formal DIF study, or operational scoring certification.

## Summary

Frozen V2 BERT replicated its original internal held-out results and achieved QWK 0.8294 (95% paired-cluster bootstrap CI 0.8237–0.8358) and MAE 0.3923 on 10,400 screened essays from the separate PERSUADE 2.0 test release. Relative to TF-IDF + Ridge, external QWK improved by 0.0964 (95% CI 0.0890–0.1042) and MAE decreased by 18.56%. The model continued to over-score on average (+0.0875). ELL agreement improved compared with both baselines, but a prompt-and-score-conditional residual gap persisted and was larger on the separate release. Truncation diagnostics show higher error among longer essays. These are descriptive findings, not a fairness claim or evidence of suitability for high-stakes scoring.

## 1. Data, integrity and methods

- 9,355 training, 3,119 validation, 3,119 internal test essays from the V2 preparation of the training release; 10,402 essays in the normalized separate test release before overlap screening.
- Initial external validation **stopped as designed**: one external ID matched V2 training (no matching normalized text), one external normalized text matched V2 internal test (different ID); zero validation overlaps. Two distinct external records were excluded conservatively, producing 10,400 essays (99.9808% retained). The local recheck passed.
- This is a documented protocol deviation from evaluating the entire official test file: evaluate the screened subset, not the official unmodified benchmark. Exclusions were based on identifiers/text, not scores or model outcomes. Raw data and checkpoints remain local. No BERT retraining, no threshold adjustment.
- Evaluation reports supplied by the author: internal-only and combined internal/external JSONs. The complete internal result structures are identical; all provenance fields match except the external source hash. Both replicate the original V2 evaluation fingerprint and five metrics (within the pre-specified 1e-8 tolerance). These JSON consistency checks do not independently authenticate the underlying local input files or original training history.
- Three text-only models: frozen TF-IDF + Ridge, fixed nine-feature linguistic Ridge (alpha=10, fitted on training only), and frozen BERT. Predictions rounded half-up and clipped to 1–6. ELL and prompt are evaluation metadata only.
- 1,000 paired cluster-bootstrap replicates, seed 42; all 1,000 valid for reported primary intervals; cluster counts equal essay counts (3,119 and 10,400), so unavailable writer-level dependence is not accounted for. Intervals are conditional on fitted models, not training variability. Exploratory comparisons are not multiplicity-adjusted.
- References and rationale: [pre-analysis protocol](../v3/VALIDATION_PROTOCOL.md), [literature review](../v3/LITERATURE_REVIEW.md). Williamson, Xi & Breyer (2012), Ramineni & Williamson (2013), and Crossley et al. (2024) motivate the framework, not universal acceptance thresholds.

## 2. Agreement and uncertainty

Metrics are proportions or rubric points, with 95% percentile intervals for QWK, MAE, signed error and paired model differences. Higher QWK/exact/adjacent is better, lower MAE is better, positive signed error indicates overprediction relative to human reference scores.

### Internal test (n=3,119)

| Model | QWK (95% CI) | MAE (95% CI) | Exact | Adjacent | Signed error (95% CI) |
| --- | --- | --- | --- | --- | --- |
| TF-IDF + Ridge | 0.7430 [0.7289, 0.7559] | 0.4764 [0.4591, 0.4950] | 0.5431 | 0.9804 | 0.0410 [0.0157, 0.0651] |
| Linguistic Ridge | 0.7563 [0.7397, 0.7705] | 0.4562 [0.4373, 0.4755] | 0.5819 | 0.9663 | 0.0022 [-0.0228, 0.0273] |
| BERT | 0.8347 [0.8227, 0.8450] | 0.3915 [0.3735, 0.4101] | 0.6258 | 0.9836 | 0.0991 [0.0760, 0.1225] |

| Model minus TF-IDF | Δ QWK (95% CI) | Δ MAE (95% CI) | Δ exact (95% CI) | Δ adjacent (95% CI) | Δ signed error (95% CI) |
| --- | --- | --- | --- | --- | --- |
| Linguistic Ridge | 0.0132 [-0.0038, 0.0293] | -0.0202 [-0.0420, 0.0029] | 0.0388 [0.0180, 0.0580] | -0.0141 [-0.0212, -0.0083] | -0.0388 [-0.0616, -0.0167] |
| BERT | 0.0916 [0.0789, 0.1043] | -0.0850 [-0.1058, -0.0641] | 0.0827 [0.0625, 0.1036] | 0.0032 [-0.0022, 0.0083] | 0.0580 [0.0356, 0.0802] |

### Screened separate-release test (n=10,400)

| Model | QWK (95% CI) | MAE (95% CI) | Exact | Adjacent | Signed error (95% CI) |
| --- | --- | --- | --- | --- | --- |
| TF-IDF + Ridge | 0.7330 [0.7256, 0.7403] | 0.4817 [0.4719, 0.4921] | 0.5444 | 0.9739 | 0.0354 [0.0219, 0.0488] |
| Linguistic Ridge | 0.7497 [0.7408, 0.7581] | 0.4777 [0.4667, 0.4892] | 0.5642 | 0.9629 | -0.0275 [-0.0420, -0.0140] |
| BERT | 0.8294 [0.8237, 0.8358] | 0.3923 [0.3826, 0.4021] | 0.6288 | 0.9797 | 0.0875 [0.0748, 0.0992] |

| Model minus TF-IDF | Δ QWK (95% CI) | Δ MAE (95% CI) | Δ exact (95% CI) | Δ adjacent (95% CI) | Δ signed error (95% CI) |
| --- | --- | --- | --- | --- | --- |
| Linguistic Ridge | 0.0167 [0.0081, 0.0255] | -0.0040 [-0.0164, 0.0086] | 0.0198 [0.0086, 0.0318] | -0.0111 [-0.0148, -0.0072] | -0.0629 [-0.0746, -0.0512] |
| BERT | 0.0964 [0.0890, 0.1042] | -0.0894 [-0.1026, -0.0765] | 0.0844 [0.0728, 0.0965] | 0.0058 [0.0025, 0.0093] | 0.0521 [0.0391, 0.0645] |

BERT improves QWK and MAE over TF-IDF on both tests, with corresponding paired intervals excluding zero. The external exact- and adjacent-agreement improvements also exclude zero; the internal adjacent-agreement difference does not. Linguistic Ridge has an external QWK gain but its external MAE delta interval includes zero. BERT exceeds Linguistic Ridge on point estimates of QWK and MAE; no direct paired BERT-versus-linguistic interval was estimated. BERT external QWK is 0.0053 lower than internal, MAE 0.0008 higher; this is cross-release descriptive stability, not a formal equivalence test or cross-assessment transfer.

## 3. ELL subgroup agreement and conditional residuals

### Internal

| ELL status | n | Model | QWK (95% CI) | MAE (95% CI) | Signed error |
| --- | --- | --- | --- | --- | --- |
| No | 2682 | TF-IDF + Ridge | 0.7447 [0.7301, 0.7585] | 0.4720 [0.4534, 0.4911] | 0.0127 |
| No | 2682 | Linguistic Ridge | 0.7705 [0.7550, 0.7870] | 0.4374 [0.4142, 0.4590] | -0.0160 |
| No | 2682 | BERT | 0.8319 [0.8204, 0.8442] | 0.3952 [0.3740, 0.4142] | 0.0984 |
| Unknown | 159 | TF-IDF + Ridge | 0.6704 [0.5929, 0.7413] | 0.4528 [0.3711, 0.5409] | 0.0000 |
| Unknown | 159 | Linguistic Ridge | 0.7129 [0.6389, 0.7746] | 0.5220 [0.4277, 0.6164] | -0.2956 |
| Unknown | 159 | BERT | 0.7871 [0.7195, 0.8378] | 0.4025 [0.3208, 0.4843] | 0.1006 |
| Yes | 278 | TF-IDF + Ridge | 0.6470 [0.5865, 0.7040] | 0.5324 [0.4640, 0.5971] | 0.3381 |
| Yes | 278 | Linguistic Ridge | 0.5549 [0.4564, 0.6394] | 0.6007 [0.5180, 0.6871] | 0.3489 |
| Yes | 278 | BERT | 0.7976 [0.7421, 0.8417] | 0.3489 [0.2914, 0.4101] | 0.1043 |

| Group | BERT−TF-IDF QWK (95% CI) | BERT−TF-IDF MAE (95% CI) |
| --- | --- | --- |
| No | 0.0871 [0.0744, 0.1008] | -0.0768 [-0.1007, -0.0537] |
| Unknown | 0.1166 [0.0393, 0.1926] | -0.0503 [-0.1448, 0.0442] |
| Yes | 0.1505 [0.0997, 0.2003] | -0.1835 [-0.2518, -0.1115] |

### Screened separate release

| ELL status | n | Model | QWK (95% CI) | MAE (95% CI) | Signed error |
| --- | --- | --- | --- | --- | --- |
| No | 8984 | TF-IDF + Ridge | 0.7371 [0.7290, 0.7455] | 0.4820 [0.4707, 0.4929] | 0.0127 |
| No | 8984 | Linguistic Ridge | 0.7637 [0.7548, 0.7727] | 0.4673 [0.4549, 0.4791] | -0.0521 |
| No | 8984 | BERT | 0.8292 [0.8231, 0.8357] | 0.3957 [0.3848, 0.4063] | 0.0874 |
| Unknown | 502 | TF-IDF + Ridge | 0.6042 [0.5479, 0.6554] | 0.4143 [0.3685, 0.4602] | -0.0319 |
| Unknown | 502 | Linguistic Ridge | 0.6870 [0.6415, 0.7264] | 0.4761 [0.4303, 0.5220] | -0.3127 |
| Unknown | 502 | BERT | 0.7735 [0.7351, 0.8089] | 0.3486 [0.3047, 0.3904] | 0.0936 |
| Yes | 914 | TF-IDF + Ridge | 0.6120 [0.5749, 0.6440] | 0.5164 [0.4803, 0.5525] | 0.2954 |
| Yes | 914 | Linguistic Ridge | 0.5565 [0.5123, 0.5990] | 0.5810 [0.5383, 0.6247] | 0.3709 |
| Yes | 914 | BERT | 0.7566 [0.7266, 0.7846] | 0.3829 [0.3490, 0.4168] | 0.0853 |

| Group | BERT−TF-IDF QWK (95% CI) | BERT−TF-IDF MAE (95% CI) |
| --- | --- | --- |
| No | 0.0922 [0.0842, 0.1006] | -0.0863 [-0.1001, -0.0726] |
| Unknown | 0.1693 [0.1196, 0.2253] | -0.0657 [-0.1255, -0.0100] |
| Yes | 0.1446 [0.1118, 0.1778] | -0.1335 [-0.1761, -0.0908] |

| Test | Supported prompt × score cells | TF-IDF Yes−No | Linguistic Yes−No | BERT Yes−No |
| --- | --- | --- | --- | --- |
| test | 5 | -0.1545 | 0.1104 | -0.1255 |
| external | 22 | -0.1868 | 0.0620 | -0.2620 |

The external ELL Yes vs No QWK gap narrows from 0.1251 for TF-IDF to 0.0726 for BERT; BERT reduces MAE for ELL Yes by 0.1335 (95% CI for BERT−TF-IDF −0.1761 to −0.0908), and unadjusted ELL Yes signed error falls from +0.2954 to +0.0853. Nevertheless, BERT's equal-weight within-prompt/human-score residual gap is **−0.2620** external vs −0.1255 internal (different supported cells). Negative means lower residual for Yes than No conditional on these cells, not absolute underscoring overall. This external conditional gap is larger in magnitude than TF-IDF's −0.1868; linguistic has the opposite sign. The analyses are descriptive; no interval was calculated for this statistic, no causal attribution, formal DIF, or fairness certification. Groups differ in score and prompt mix; Unknown is missing metadata. The 10-per-group cell threshold and different support across releases constrain comparisons.

## 4. Score distributions and errors

BERT compresses rubric extremes (overprediction at score 1; underprediction at score 6), despite slight average overprediction. 

### test

| Human score | Human count | Predicted count | BERT mean signed error | BERT MAE |
| --- | --- | --- | --- | --- |
| 1 | 102 | 47 | 0.7745 | 0.7745 |
| 2 | 674 | 626 | 0.3190 | 0.3487 |
| 3 | 977 | 1038 | 0.0901 | 0.3316 |
| 4 | 858 | 787 | 0.0466 | 0.4359 |
| 5 | 405 | 522 | -0.1259 | 0.3630 |
| 6 | 103 | 99 | -0.6019 | 0.6019 |

| Human / predicted | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 37 | 53 | 10 | 2 | 0 | 0 |
| 2 | 10 | 453 | 198 | 12 | 1 | 0 |
| 3 | 0 | 118 | 665 | 182 | 12 | 0 |
| 4 | 0 | 2 | 163 | 493 | 193 | 7 |
| 5 | 0 | 0 | 2 | 95 | 260 | 48 |
| 6 | 0 | 0 | 0 | 3 | 56 | 44 |

BERT Pearson r (discrete scores): 0.8380; under-score 0.1440; over-score 0.2302; disagreement >1 0.0164; raw prediction outside 1–6 0.0026.

### external

| Human score | Human count | Predicted count | BERT mean signed error | BERT MAE |
| --- | --- | --- | --- | --- |
| 1 | 418 | 150 | 0.8828 | 0.8828 |
| 2 | 2481 | 2412 | 0.3023 | 0.3410 |
| 3 | 3425 | 3659 | 0.0669 | 0.3320 |
| 4 | 2536 | 2371 | -0.0134 | 0.4235 |
| 5 | 1214 | 1548 | -0.1499 | 0.3558 |
| 6 | 326 | 260 | -0.6810 | 0.6810 |

| Human / predicted | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 101 | 270 | 43 | 3 | 1 | 0 |
| 2 | 48 | 1685 | 701 | 44 | 3 | 0 |
| 3 | 1 | 452 | 2354 | 554 | 63 | 1 |
| 4 | 0 | 5 | 544 | 1478 | 498 | 11 |
| 5 | 0 | 0 | 17 | 273 | 799 | 125 |
| 6 | 0 | 0 | 0 | 19 | 184 | 123 |

BERT Pearson r (discrete scores): 0.8326; under-score 0.1484; over-score 0.2228; disagreement >1 0.0203; raw prediction outside 1–6 0.0010.

## 5. Input length and prompt diagnostics

| Test | Truncation stratum | n | BERT QWK | MAE | Exact | Signed error |
| --- | --- | --- | --- | --- | --- | --- |
| test | not_truncated | 1902 | 0.7249 | 0.3260 | 0.6814 | 0.0368 |
| test | truncated | 1217 | 0.6473 | 0.4938 | 0.5390 | 0.1964 |
| external | not_truncated | 6883 | 0.7212 | 0.3288 | 0.6786 | 0.0362 |
| external | truncated | 3517 | 0.6424 | 0.5166 | 0.5314 | 0.1879 |

512-token limit (including special tokens): 39.02% of internal and 33.82% of external essays exceeded the limit. Truncated essays have higher MAE and signed error on both releases; external MAE rises from 0.3288 to 0.5166. Length, prompt and human-score composition may confound this comparison: truncation is not randomized. Long-document models are a future experiment, not an established improvement.

Prompt-level QWK is distribution-dependent: 15 internal prompt strata reported (BERT QWK 0.6760–0.8180), 14 on the separate release (0.6941–0.8292). These are within-prompt descriptive results, not evidence of unseen-prompt generalization. 

| Test | Prompt | n | TF-IDF QWK | Linguistic QWK | BERT QWK | BERT MAE |
| --- | --- | --- | --- | --- | --- | --- |
| test | "A Cowboy Who Rode the Waves" | 150 | 0.4435 | 0.5007 | 0.7520 | 0.2667 |
| test | Car-free cities | 189 | 0.6031 | 0.6169 | 0.7270 | 0.4815 |
| test | Cell phones at school | 167 | 0.5108 | 0.6508 | 0.7405 | 0.3653 |
| test | Community service | 152 | 0.4810 | 0.6471 | 0.7048 | 0.4211 |
| test | Distance learning | 315 | 0.7113 | 0.6784 | 0.8180 | 0.4127 |
| test | Does the electoral college work? | 344 | 0.6895 | 0.6229 | 0.8069 | 0.4157 |
| test | Driverless cars | 300 | 0.5312 | 0.7217 | 0.7486 | 0.3533 |
| test | Exploring Venus | 191 | 0.6568 | 0.6874 | 0.7978 | 0.4346 |
| test | Facial action coding system | 219 | 0.6946 | 0.6798 | 0.8122 | 0.3196 |
| test | Grades for extracurricular activities | 150 | 0.4638 | 0.6171 | 0.7027 | 0.3733 |
| test | Mandatory extracurricular activities | 175 | 0.6284 | 0.7145 | 0.7997 | 0.3886 |
| test | Phones and driving | 139 | 0.6273 | 0.6969 | 0.7280 | 0.4317 |
| test | Seeking multiple opinions | 315 | 0.6132 | 0.7159 | 0.7459 | 0.3492 |
| test | Summer projects | 154 | 0.6419 | 0.6626 | 0.6760 | 0.5000 |
| test | The Face on Mars | 159 | 0.5031 | 0.7186 | 0.7563 | 0.3899 |
| external | "A Cowboy Who Rode the Waves" | 684 | 0.4903 | 0.4895 | 0.7038 | 0.3363 |
| external | Car-free cities | 976 | 0.5908 | 0.5690 | 0.6941 | 0.5123 |
| external | Cell phones at school | 827 | 0.5631 | 0.6734 | 0.7728 | 0.3047 |
| external | Community service | 774 | 0.5214 | 0.6740 | 0.7515 | 0.3424 |
| external | Distance learning | 659 | 0.7385 | 0.7022 | 0.8182 | 0.4416 |
| external | Does the electoral college work? | 228 | 0.6523 | 0.6545 | 0.8205 | 0.4167 |
| external | Driverless cars | 500 | 0.5229 | 0.6856 | 0.7226 | 0.3800 |
| external | Exploring Venus | 934 | 0.6177 | 0.6571 | 0.8030 | 0.4261 |
| external | Facial action coding system | 1064 | 0.6785 | 0.6870 | 0.8292 | 0.3741 |
| external | Grades for extracurricular activities | 811 | 0.5261 | 0.6644 | 0.7327 | 0.3514 |
| external | Mandatory extracurricular activities | 831 | 0.7007 | 0.7425 | 0.7922 | 0.3610 |
| external | Phones and driving | 465 | 0.5268 | 0.6545 | 0.7362 | 0.3570 |
| external | Summer projects | 875 | 0.6361 | 0.6645 | 0.7291 | 0.4571 |
| external | The Face on Mars | 764 | 0.4946 | 0.7105 | 0.7641 | 0.3992 |

## 6. Provenance (reported local hashes, not independently recomputed from raw artifacts)

| Artifact | SHA-256 |
| --- | --- |
| V2 evaluation fingerprint | 8f6e0cefe67c47e983ad39610a63c257f4fcd061c4e1f12ec0ee00269345821a |
| External evaluation fingerprint | df3caa809a68764ea7491384c5e0fb6f53752fe240322f8a685de34aaa15c654 |
| Derived external CSV | 3bf761327ed9f0c7b413c5deb474e8345b0752f3c479ace81099397cf698c80e |
| Raw official test CSV (author’s terminal audit) | 8b4cbbda471b313e5d11da10d4fc2659defa1a8f710639e98d011e1c7141d3a6 |
| train split CSV | a8f9521b87a3e305052a797f983e378fe782b34659acde93bb67abeff50879d6 |
| validation split CSV | 5e3ada94c8d5b4e0cddd58a9a8d097c25993b4f0ed8c0bf6462fe3374f1eef70 |
| test split CSV | 8327f0824cd8ca60ac058ec2de32f5e6387894695d01a700d95c959b758c18da |
| TF-IDF joblib | 28ca8fef7efde16daf5de04c18f6401f50d41a09adbd2cc99b72e109caa16660 |
| BERT run config | 74b81ddbb656b633e6322decbcb47d16c17e1fdcc8f409a0fd163953901d9463 |
| BERT config.json | c979cf758323f6c0c65501b29b443274b575a48f14ccb3a3162bb5df718f7158 |
| BERT model.safetensors | f54458b9b59fe04e1e573e8d7248a5bd9ceb1e7a25e27f4a5dfd40b1009c9299 |
| BERT special_tokens_map.json | b6d346be366a7d1d48332dbc9fdf3bf8960b5d879522b7799ddba59e76237ee3 |
| BERT tokenizer.json | 91f1def9b9391fdabe028cd3f3fcc4efd34e5d1f08c3bf2de513ebb5911a1854 |
| BERT tokenizer_config.json | 1f92c93d2e31974acffab86d48e80a9357acb18c68346c5472ef1d12c72d5d77 |
| BERT vocab.txt | 07eced375cec144d27c900241f3e339478dec958f92fddbc551f295c992038a3 |
| Supplied internal report JSON | 8d0e85a32098bd9ebd188d8756e7de905c9d8841f9dc57a33bd00556b3546156 |
| Supplied combined report JSON | a11a10794804a75403defcc3d7af52597b3b209f1f0796a7a03eee07a1b3d0ed |

Device MPS; batch size 4; max length 512; seed 42; bootstrap 1,000; min group n=30; min cell n=10. Reported versions: numpy 2.4.6, pandas 2.3.3, scikit-learn 1.9.1, joblib 1.6.0, torch 2.16.0, transformers 4.57.6.

## 7. Conclusion and limitations

The V3 computational experiment is complete. Frozen-model batch inference is verified by reported metric parity, including reproduction in two runs; the separate single-response `aes.predict` CLI check remains a distinct pending item. The study supports improved agreement/error and stable separate-release results in the screened corpus, not an ETS benchmark, official unmodified competition score, writer-independent or out-of-domain validation, psychometric validation of operational use, or proof of fairness. No independent human-human reliability, external construct measures, writer identity linkage, upstream revision authentication or secure qualitative rubric review has been provided. Source files and weights were not independently inspected in this documentation review. Preserve all original runs; no test tuning. A future V4 should preregister a length-aware model comparison with a fresh untouched evaluation set, address conditional subgroup differences, and seek appropriate independent measurements.

## References

See [V3 literature review](../v3/LITERATURE_REVIEW.md) for the complete references. Key references: [Williamson, Xi & Breyer (2012)](https://doi.org/10.1111/j.1745-3992.2011.00223.x), [Ramineni & Williamson (2013)](https://doi.org/10.1016/j.asw.2012.10.004), [Crossley et al. (2024)](https://doi.org/10.1016/j.asw.2024.100865), [Mayfield & Black (2020)](https://aclanthology.org/2020.bea-1.15/).
