# Model card — research prototype

**Status:** no trained real-data model or validated transformer checkpoint delivered.

## Intended use
Experimentation with ordinal essay scoring and human–machine agreement, and exploration of descriptive subgroup scoring errors. Use with public research data only, following dataset terms and appropriate privacy review.

## Excluded uses
High-stakes grading, admissions, educational placement, diagnosis, automated sanctions, decisions about individual learners, or replacement of trained raters. No fairness, disability, language proficiency, or protected-trait prediction from text is intended.

## Data
Synthetic data generator included for software verification. PERSUADE 2.0 is an optional external public research dataset (CC BY 4.0); no student responses or identifiable information are distributed. Document provenance, subgroup definitions, missingness, prompts, reference rater process, and limitations before interpreting real experiments.

## Evaluation limitations
Single internal held-out split, fixed ordinal score mapping, limited input length, possible prompt and writer dependence, non-causal subgroup comparison, and potentially biased reference labels. QWK and subgroup QWK can vary with score prevalence. The score-standardized residual uses equally weighted shared score levels rather than a causal adjustment or formal DIF test.

## Release checklist
- Record dataset release and checksum, writer/group split handling, package versions, model checkpoint revision, hyperparameters and seed.
- Record train/validation/test counts, score/prompt distributions, truncation and demographic missingness.
- Report QWK, MAE, confusion matrix, signed errors and subgroup metrics with uncertainty, appropriate suppression, prompt-conditional sensitivity, and rater reliability where available.
- Review error cases securely; do not publish student text, IDs or small cells.
- Avoid reporting synthetic scores as a scientific result.
- Independently reproduce and explain the work before describing it on a résumé or in an interview.
