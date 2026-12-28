# Literature review: automated essay scoring and psychometric validity

## 1. Evaluation as a validity argument, not a leaderboard

Williamson, Xi, and Breyer (2012) propose a framework encompassing scoring-purpose fit, human-machine agreement, independent measures, generalization, and subgroup consequences. Ramineni and Williamson (2013) elaborate the psychometric practices used by ETS to evaluate automated essay scoring (AES), including score distributions, associations with human scores and other variables, and subgroup comparisons. V3 operationalizes only the subset of this framework possible with the available data; human rater reliability, independent constructs, and consequences remain untested.

The ETS e-rater literature describes feature-based writing scoring and regression modeling (Attali & Burstein, 2006). Bridgeman, Trapani, and Attali (2012) examine human versus machine scoring differences across demographic groups; V3 consequently reports both aggregate and conditional subgroup errors rather than assuming similar accuracy establishes fairness. An ETS TOEFL report further compares e-rater and human scores across tasks and subgroups and discusses agreement thresholds for particular uses. Its criteria cannot simply be transferred to PERSUADE or to a different model.

## 2. Why compare a transformer with simpler models?

BERT (Devlin et al., 2019) provides contextual representations suitable for downstream adaptation. Mayfield and Black (2020) discuss AES fine-tuning tradeoffs relative to classical approaches, including computational costs; Uto (2021) surveys deep-learning AES methods and remaining challenges. These motivate a transparent linguistic proxy model and the existing TF-IDF/Ridge comparator alongside frozen V2 BERT. The proxy features are deliberately limited and do not measure all writing constructs or implement the copyrighted/proprietary e-rater system.

## 3. Data and measurement

PERSUADE 1.0 (Crossley et al., 2022) introduced an argumentative-writing corpus for discourse modeling. PERSUADE 2.0 (Crossley et al., 2024) extends the corpus; its article describes more than 25,000 US grades 6–12 argumentative essays across 15 prompts and two task types. Use the documented official release boundaries, not file names alone. Project V2 denotes an experiment version; PERSUADE 2.0 denotes a corpus release. They are separate concepts. The V2 internal test is a subdivision of its training-source release; the separate official test is a stronger generalization check but still comes from the same corpus family.

Weighted kappa (Cohen, 1968) accounts for the ordinal seriousness of disagreements. Quadratic weighting penalizes large score differences more strongly. It depends on score distributions and must be interpreted with error magnitude, marginal distributions, human-human agreement when available, and subgroup sizes.

## 4. Possible future independent assessments

The LDC TOEFL11 corpus is a separate licensed resource of non-native English writing, not a supplied ETS operational scoring dataset. Before using it, verify access terms, rating labels, rubric and population; do not treat its proficiency categories as interchangeable with PERSUADE 1–6 scores. ASAP 2.0 is related to PERSUADE; check documented overlap and exact text/IDs before using it as an independent benchmark. V3 uses neither and does not claim ETS data or ETS certification.

## References

- Attali, Y., & Burstein, J. (2006). Automated essay scoring with e-rater V.2. *Journal of Technology, Learning, and Assessment, 4*(3). [Paper](https://files.eric.ed.gov/fulltext/EJ843852.pdf).
- Bridgeman, B., Trapani, C., & Attali, Y. (2012). Comparison of human and machine scoring of essays: Differences by gender, ethnicity, and country. *Applied Measurement in Education, 25*(1), 27–40. [DOI](https://doi.org/10.1080/08957347.2012.635502).
- Cohen, J. (1968). Weighted kappa: Nominal scale agreement with provision for scaled disagreement or partial credit. *Psychological Bulletin, 70*(4), 213–220. [DOI](https://doi.org/10.1037/h0026256).
- Crossley, S. A., et al. (2022). The persuasive essays for rating, selecting, and understanding argumentative and discourse elements (PERSUADE) corpus 1.0. *Assessing Writing, 54*, 100667. [DOI](https://doi.org/10.1016/j.asw.2022.100667).
- Crossley, S. A., et al. (2024). A large-scale corpus for assessing written argumentation: PERSUADE 2.0. *Assessing Writing, 61*, 100865. [DOI](https://doi.org/10.1016/j.asw.2024.100865); [official corpus repository](https://github.com/scrosseye/persuade_corpus_2.0).
- Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. *NAACL-HLT*. [ACL Anthology](https://aclanthology.org/N19-1423/).
- Mayfield, E., & Black, A. W. (2020). Should you fine-tune BERT for automated essay scoring? *BEA Workshop*. [ACL Anthology](https://aclanthology.org/2020.bea-1.15/).
- Ramineni, C., & Williamson, D. M. (2013). Automated essay scoring: Psychometric guidelines and practices. *Assessing Writing, 18*(1), 25–39. [DOI](https://doi.org/10.1016/j.asw.2012.10.004).
- Uto, M. (2021). A review of deep-neural automated essay scoring models. *Behaviormetrika, 48*, 459–484. [DOI](https://doi.org/10.1007/s41237-021-00142-y).
- Williamson, D. M., Xi, X., & Breyer, F. J. (2012). A framework for evaluation and use of automated scoring. *Educational Measurement: Issues and Practice, 31*(1), 2–13. [DOI](https://doi.org/10.1111/j.1745-3992.2011.00223.x).
- ETS (2012). *Evaluation of the e-rater scoring engine for the TOEFL independent and integrated prompts*. [Research report](https://www.ets.org/research/policy_research_reports/publications/report/2012/jejc.html).
- Linguistic Data Consortium. *TOEFL11* (LDC2014T06). [Catalog](https://catalog.ldc.upenn.edu/products/LDC2014T06).
- [ASAP 2.0 repository](https://github.com/scrosseye/ASAP_2.0).

This review is a targeted grounding for the implementation, not an exhaustive systematic review.
