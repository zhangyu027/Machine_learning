# Transformer-Based Automated Student Response Scoring and Fairness Evaluation

**Research portfolio project • Version 1: synthetic baseline, BERT training/evaluation and saved-model inference validated on macOS; Version 2: real-data baseline and BERT evaluated on matching internal test data; Version 3: empirical psychometric evaluation complete**

An educational measurement research prototype comparing a conventional NLP baseline with a fine-tuned BERT encoder for predicting holistic writing scores (1–6). The central research question is whether a transformer can improve held-out human–machine agreement while maintaining acceptable error patterns across student subgroups.

This repository is an AI-assisted starter for independent review, execution and extension. Version 1 is a completed synthetic smoke test; do not present it as a completed real-data experiment, independently authored work, or a validated scoring system. No CDE, clinical, or other confidential records are used.

## Latest validated milestone — December 30, 2026

Version 3 completed locally; see the empirical results section below. The December 22 V2 milestone is preserved for historical context.

The AI-assisted research prototype was executed on a macOS Apple Silicon (arm64) development environment. Version 1 training, evaluation, comparison and standalone saved-model inference are complete on synthetic data. Version 2 real-data baseline and BERT fine-tuning, checkpoint selection, held-out evaluation and descriptive ELL subgroup comparison are complete based on the recorded local run. A separate Version 2 saved-model CLI inference check is pending.

| Component | Verified result |
|---|---|
| Conda environment | `student_scoring` — Python 3.11.18 |
| Core dependencies (Version 1 recorded environment) | NumPy 2.4.6, pandas 2.3.3, scikit-learn 1.9.1, Joblib 1.6.0 |
| Transformer dependencies | Version 1: PyTorch 2.15.0, Transformers 4.57.6; Version 2: PyTorch 2.16.0, MPS available; current package freeze recorded locally |
| Unit tests | 6/6 passed |
| Synthetic data preparation | 480 examples; 288 training, 96 validation, 96 test |
| Baseline training and evaluation | Completed |
| Baseline local inference | Completed; fictional example returned score 2 (raw output approximately 2.3554) |
| Version 1 BERT fine-tuning | Completed: 1 epoch, batch size 4, max length 128; validation and test evaluation completed |
| Version 1 saved BERT single-response inference | Verified; fictional example returned score 2 (raw output 1.9253547191619873) |
| Held-out comparative report | Completed; matching evaluation-data fingerprint |
| Version 2 real-data evaluation | BERT test QWK 0.8347 vs. TF-IDF 0.7430; matching evaluation fingerprint; standalone Version 2 inference pending |

### Verified saved-model inference (December 17, 2026)

The saved fine-tuned BERT checkpoint was loaded in a separate CLI invocation on macOS using the same maximum length as training (128):

```bash
python -m aes.predict --type transformer --model runs/demo-bert/model \
  --max-length 128 --text "A fictional response about school gardens."
```

```json
{"research_demo_score": 2, "raw_model_output": 1.9253547191619873, "warning": "Research prototype; not for real grading or placement."}
```

This is a functional checkpoint-reload and inference check, not evidence that score 2 is a correct human rubric score.

### Synthetic baseline and BERT results

| Metric | Validation (n=96) | Test (n=96) |
|---|---:|---:|
| Quadratic weighted kappa (QWK) | 1.000 | 1.000 |
| Mean absolute error (MAE) | 0.000 | 0.000 |
| Exact agreement | 100% | 100% |
| Adjacent agreement | 100% | 100% |
| Mean signed error | 0.000 | 0.000 |

**BERT evaluation (one epoch; training loss 3.1226):**

| Metric | Validation (n=96) | Test (n=96) |
|---|---:|---:|
| QWK | 0.9651 | 0.9718 |
| MAE | 0.1979 | 0.1458 |
| Exact agreement | 80.21% | 85.42% |
| Adjacent agreement | 100% | 100% |
| Mean signed error | -0.1979 | -0.1458 |
| Under-scoring rate | 19.79% | 14.58% |
| Over-scoring rate | 0% | 0% |

The held-out comparison used the same 96 synthetic examples (matching evaluation-data fingerprints). BERT matched 82/96 scores and under-scored the remaining 14 by one point. The TF-IDF baseline was perfect on the artificial data.

| Synthetic subgroup | N | BERT QWK | BERT MAE | BERT signed error |
|---|---:|---:|---:|---:|
| demo-A | 36 | 0.9794 | 0.1111 | -0.1111 |
| demo-B | 30 | 0.9623 | 0.2000 | -0.2000 |
| demo-C | 30 | 0.9710 | 0.1333 | -0.1333 |

**Interpretation:** The fictional examples intentionally contain score-correlated patterns; these are software smoke-test results only, not evidence of real-world scoring performance or fairness. For all three groups the score-standardized signed error was zero, but common support existed only at score level 1. This does not establish subgroup fairness. See the [generated synthetic comparison](reports/synthetic_comparison.md) for both models' metrics.

### Version 2: real-data experiment

The [PERSUADE 2.0 experiment protocol](reports/V2_PERSUADE_EXPERIMENT.md) and local split-audit module (`aes/audit.py`) are now available. The PERSUADE 2.0 training release has been processed into 15,593 unique essays (9,355 training; 3,119 validation; 3,119 internal test). The split audit passed and the real-data TF-IDF baseline achieved held-out QWK 0.7430, MAE 0.4764 and adjacent agreement 98.04%. ELL subgroup diagnostics and limitations are detailed in the [Version 2 baseline results](reports/V2_BASELINE_RESULTS.md). On December 22, 2026, BERT completed three epochs on Apple Silicon MPS (9,355 training essays), with checkpoint selection by validation QWK. The real-data comparison confirmed an identical evaluation-data fingerprint for both models.

| Internal test metric (N=3,119) | TF-IDF + Ridge | BERT |
|---|---:|---:|
| QWK | 0.7430 | 0.8347 |
| MAE | 0.4764 | 0.3915 |
| Exact agreement | 54.31% | 62.58% |
| Adjacent agreement | 98.04% | 98.36% |
| Mean signed error | +0.0410 | +0.0991 |
| Under-scoring rate | 21.06% | 14.40% |
| Over-scoring rate | 24.62% | 23.02% |

QWK increased by 0.0916 (12.3% relative), and MAE fell by 17.8%. Exact agreement increased by 8.27 percentage points. The BERT checkpoint selected at epoch 3 achieved validation QWK 0.8206.

| ELL status | N | Baseline QWK | BERT QWK | Baseline MAE | BERT MAE |
|---|---:|---:|---:|---:|---:|
| No | 2,682 | 0.7447 | 0.8319 | 0.4720 | 0.3952 |
| Yes | 278 | 0.6470 | 0.7976 | 0.5324 | 0.3489 |
| Unknown | 159 | 0.6704 | 0.7871 | 0.4528 | 0.4025 |

The observed non-ELL/ELL QWK gap narrowed from 0.0977 to 0.0343 (~64.9%), but this is not a fairness certification. Overall mean signed error became more positive. Across common human scores 2–5, BERT score-standardized signed error was +0.0878 for non-ELL, -0.0827 for ELL and +0.1981 for unknown status; score-conditional differences warrant further study. Unknown represents missing metadata.

See the [Version 2 BERT results](reports/V2_BERT_RESULTS.md) for the full training trajectory, confusion-matrix summary, subgroup results, provenance and limitations. Results were transcribed from the locally reported console and generated metrics/comparison, not independently rerun here. The matching test fingerprint does not verify training provenance, pinned upstream revision or writer-level independence. These are internal held-out results, not the official published test benchmark. Separate Version 2 saved-model inference remains pending; no model weights or student-level data are distributed. The baseline report and original experiment protocol document earlier milestones; the new BERT report supersedes their historical pending-status statements.

### Version 3: completed ETS-informed psychometric evaluation (December 30, 2026)

Frozen V2 checkpoints reproduced all five internal metrics and the original evaluation fingerprint. The separate PERSUADE 2.0 test release was screened before scoring: two of 10,402 normalized essays were excluded because of a training ID collision and an internal-test exact-text match. The 10,400 retained essays passed the local overlap recheck. This is a screened separate-release subset, not the unmodified official benchmark.

| Model | Internal QWK (N=3,119) | Separate-release QWK (N=10,400) | Separate-release MAE |
|---|---:|---:|---:|
| TF-IDF + Ridge | 0.7430 | 0.7330 | 0.4817 |
| Linguistic Ridge | 0.7563 | 0.7497 | 0.4777 |
| BERT | 0.8347 | 0.8294 | 0.3923 |

External BERT QWK 95% CI [0.8237, 0.8358]; paired QWK gain over TF-IDF +0.0964 [0.0890, 0.1042], MAE reduction 18.56%. ELL Yes QWK 0.7566 vs 0.6120 for TF-IDF, but the prompt/score-conditional Yes−No residual gap is −0.2620 across 22 supported cells (descriptive, not formal DIF). BERT over-scores by +0.0875 on average; 33.82% of external essays exceed 512 tokens, with larger errors in the truncated stratum. No causal attribution, fairness certification or operational scoring claim.

See [V3 empirical results](reports/V3_PSYCHOMETRIC_RESULTS.md), [V3 workflow](v3/README.md), [external screening](v3/EXTERNAL_SCREENING.md), [literature review](v3/LITERATURE_REVIEW.md), and [interview package](v3/INTERVIEW_PACKAGE.md). Both author-supplied JSON reports matched on all internal results and local split/checkpoint hashes. The underlying raw files and historical training provenance were not independently authenticated. Frozen batch inference is verified by report parity; standalone single-response `aes.predict` remains a distinct pending check. Keep raw data and model weights local.

## Research questions

1. Does BERT outperform TF-IDF + Ridge on quadratic weighted kappa (QWK) and mean absolute error (MAE)?
2. How do agreement and signed scoring errors vary across student groups?
3. Do differences persist when comparing errors at shared human-score levels? What is the role of prompt, score distribution and sample size?

## Design

```mermaid
flowchart TD
 A[Essay text + human score + subgroup metadata] --> B[Validate and deduplicate]
 B --> C[Group-aware train / validation / test split]
 C --> D[TF-IDF + Ridge]
 C --> E[BERT regression via PyTorch]
 D --> F[Held-out agreement and subgroup analysis]
 E --> F
 F --> G[Aggregate metrics and local inference]
```

- **Baseline:** sparse word unigrams/bigrams and Ridge regression.
- **Transformer:** pretrained BERT encoder with a one-output regression head, MSE loss, AdamW, linear warmup/decay, gradient clipping. Save the highest validation QWK checkpoint. No test-set checkpoint selection.
- **Scoring:** raw predictions rounded to nearest integer (half up) and clipped to 1–6; identical scoring rule for both models.
- **Ethics:** group and human-score metadata are used only for labels/evaluation, never as inference-time demographic features. Text can still encode proxies. Do not infer protected attributes from text. Model predictions are research outputs, not real grades.

## Quick start (synthetic end-to-end demonstration)

Python 3.10–3.12; Python 3.11 is recommended. Python 3.13 is not supported by the current package configuration. Run the following from the project directory (`12_transformer-student-response-scoring` within the Machine_learning repository).

For macOS with Anaconda, use the following tested setup. If a separate virtual environment (`.venv`) is active, run `deactivate` first. Create the Conda environment only once; on subsequent sessions activate the existing one. Confirm `python --version` reports Python 3.11 and `which python` points to that Conda environment.

```bash
conda create -n student_scoring python=3.11 -y  # first-time setup only
conda activate student_scoring
python --version
which python
python -m pip install -e .
```

Alternatively, use a compatible Python interpreter with venv: `python3.11 -m venv .venv`, then `source .venv/bin/activate` (macOS/Linux) and `python -m pip install -e .`.

Run the validated baseline workflow:

```bash
python -m unittest discover -s tests -v
python -m aes.data --synthetic --out data/demo
python -m aes.baseline --data data/demo --out runs/demo-baseline
python -m aes.predict --type baseline --model runs/demo-baseline/model.joblib --text "A fictional response about school gardens."
```

On Windows activate with `.venv\Scripts\activate`. Outputs are local and ignored by Git. The generated 480 essays are artificial and intentionally have rubric-correlated text patterns. Their apparent agreement is **not** evidence of accuracy on real essays, model fairness, human-rater agreement, or generalization.

## Transformer smoke test (training, evaluation and saved-model inference completed)

After the baseline succeeds, install and verify the optional transformer dependencies:

```bash
python -m pip install -e '.[transformer]'
python -c "import torch, transformers; print(torch.__version__); print(transformers.__version__)"
```

Run a small synthetic fine-tuning experiment before using real essays:

```bash
python -m aes.transformer --data data/demo --out runs/demo-bert \
  --model google-bert/bert-base-uncased --epochs 1 --batch-size 4 --max-length 128
```

The first run downloads pretrained model weights. The training script now supports `--device auto|cuda|mps|cpu` and batch progress via `--log-every`. Auto prefers CUDA, then MPS, then CPU. Apple MPS was used successfully for the recorded Version 2 real-data training and evaluation; run a synthetic smoke test before starting a new real-data run on a different setup. CPU training may take time. Successful completion should produce a saved checkpoint, training history, run configuration, validation metrics and test metrics in `runs/demo-bert/`.

Only once the training run finishes successfully, run:

```bash
python -m aes.predict --type transformer --model runs/demo-bert/model \
  --max-length 128 --text "A fictional response about school gardens."
python -m aes.compare --baseline runs/demo-baseline/test/metrics.json \
  --transformer runs/demo-bert/test/metrics.json --out reports/synthetic_comparison.md
```

Keep the synthetic comparison labeled as a smoke test. It is not a real-data benchmark.

## Real dataset: PERSUADE 2.0

Use the official [PERSUADE 2.0 repository](https://github.com/scrosseye/persuade_corpus_2.0) to download the corpus under CC BY 4.0. The authors provide essays and human-assigned holistic scores alongside writer characteristics. Read the [research article](https://doi.org/10.1016/j.asw.2024.100865) and dataset documentation before interpreting demographic fields. Use the official training release for an internal held-out experiment; retain the published test release separately; V3 screened the release for overlap and evaluated the retained subset without retraining.

Do not commit essays, raw demographic metadata, per-student data, or model files. Store the CSV locally in `data/raw/`. Inspect the header first because column names can differ across releases:

```bash
python -c "import pandas as pd; print(pd.read_csv('data/raw/persuade.csv', nrows=0).columns.tolist())"
```

The confirmed Version 2 subgroup column is `ell_status`. Use `--writer-col` only if a real stable writer ID is available. Change other names if needed. The commands below are for a new run; do not overwrite existing experiment artifacts:

```bash
python -m aes.data --input data/raw/persuade.csv --out data/persuade-v2-repro \
  --id-col essay_id --text-col full_text --score-col holistic_essay_score \
  --prompt-col prompt_name --group-col ell_status --seed 42
```

The adapter validates the 1–6 rubric, rejects conflicting essay-level labels/metadata, collapses discourse-element duplicates, and groups identical normalized text plus known writer identities before splitting. The train/validation/test target proportions are 60/20/20 by groups, not exact row counts. Inspect partition distributions before training. Random within-corpus evaluation does not establish generalization to unseen prompts, ages, schools, or tests. If writer identifiers are absent, writer-level leakage cannot be ruled out. Avoid reporting the published benchmark as replicated: these are internal splits.

## Train and compare

The Version 2 experiment used the `data/persuade-v2` and `runs/persuade-v2-*` paths. The example below uses the newly prepared `data/persuade-v2-repro` split and separate output paths to avoid overwriting the original experiment. Confirm the complete run configuration locally before reproduction; choose unused output paths.

```bash
python -m pip install -e '.[transformer]'
python -m aes.baseline --data data/persuade-v2-repro --out runs/persuade-v2-repro-baseline
python -m aes.transformer --data data/persuade-v2-repro --out runs/persuade-v2-repro-bert \
  --model google-bert/bert-base-uncased --epochs 3 --batch-size 4 \
  --max-length 512 --device mps --log-every 100
python -m aes.compare --baseline runs/persuade-v2-repro-baseline/test/metrics.json \
  --transformer runs/persuade-v2-repro-bert/test/metrics.json --out reports/real_comparison_repro.md
```

A GPU is recommended; use a smaller batch for limited memory. The transformer must download model files on its first run. For a reproducible experiment, pin the upstream Hugging Face revision with `--revision COMMIT_HASH` (not the default moving main branch), record package versions (`pip freeze > runs/environment.txt`), record the exact dataset release and file SHA-256, and retain the split manifest locally. The model is not guaranteed bitwise deterministic on GPU. Record the fraction of essays truncated at 512 tokens and evaluate length-dependent error; a longer or chunked encoder is a future comparison.

Both models must use the identical prepared split directory. Evaluate test only after model selection. Do not tune using the test report. To inspect multiple demographic fields, plan the fields ahead of time, keep the same split and scores, and avoid selective reporting.

## Evaluation

| Metric | Interpretation |
|---|---|
| QWK | Chance-adjusted agreement with squared ordinal disagreement weights, fixed six categories; higher is better. Undefined for a constant identical label/prediction set. |
| MAE | Average absolute error in rubric points; lower is better. |
| Exact / adjacent agreement | Fraction of predictions equal to / within one point of the human score. |
| Signed error | Mean predicted minus human score; negative indicates under-scoring. |
| Under-/over-scoring | Fraction of predictions below/above human scores. |
| Score-standardized signed error | Equal-weight within-human-score residual for score levels supported by every reported subgroup (at least five observations per cell); reduces confounding from differing score distributions, but does not establish causal fairness. |

Small groups (default N<30) are suppressed in aggregate reports; increase this threshold for actual disclosure review. Reports include a fixed-label confusion matrix and group metrics. Small groups' labels are still visible in local reports: do not publish them without privacy review. Human-assigned scores are reference labels, not infallible truth. Subgroup agreement depends on score distributions, prompt mix, missing demographic data, label reliability, and sampling; compare residuals and MAE alongside QWK. A zero mean signed error can mask large opposite-direction errors. V2 comparisons were descriptive. V3 adds conditional paired bootstrap intervals and prompt-conditional analyses, but does not establish formal DIF or fairness certification. Human-rater reliability and wider validity evidence remain necessary before any consequential use.

## Local inference / deployable container

```bash
python -m aes.predict --type transformer --model runs/persuade-v2-bert/model \
  --max-length 512 --text "A fictional response written solely for the demonstration."
# Baseline container (trusted artifacts only)
docker build -t essay-scoring-demo .
docker run --rm -v "$PWD/runs/persuade-v2-baseline:/model:ro" essay-scoring-demo \
  --type baseline --model /model/model.joblib --text "A fictional response."
```

The standalone Version 2 inference command above is a pending verification, not a reported result. Dockerfile packages the baseline inference CLI, not a hosted production API or transformer GPU service. Use the same max length as training. Never load untrusted joblib files. Human review is required for any real scoring use. No external API or logging of student text is configured.

## Repository map

- `aes/data.py`: corpus adapter, synthetic generation and grouped splits
- `aes/audit.py`: Version 2 local split checks and reproducibility hashes
- `aes/baseline.py`: conventional ML baseline
- `aes/transformer.py`: BERT fine-tuning and checkpoint selection
- `aes/metrics.py`: psychometric metrics and subgroup diagnostics
- `aes/compare.py`: aggregate comparative Markdown report
- `aes/predict.py`: local model inference
- `tests/test_core.py`: deterministic metric and data validation tests
- `reports/SMOKE_TEST.md`: original baseline test record
- `reports/synthetic_comparison.md`: verified Version 1 comparison
- `reports/V2_PERSUADE_EXPERIMENT.md`: original real-data execution protocol and release gates (historical status)
- `reports/V2_BASELINE_RESULTS.md`: Version 2 baseline results
- `reports/V2_BERT_RESULTS.md`: Version 2 BERT and comparative evaluation results
- `MODEL_CARD.md`: intended use, limits and release checklist
- `.github/workflows/ci.yml`: example baseline smoke workflow (local tests executed; hosted CI pending; in a monorepo, workflows must be configured at the repository root to run)

## Status and next steps

- [x] Python 3.11 Conda environment and baseline dependencies installed on macOS
- [x] Data preparation, duplicate-safe split, baseline training and inference exercised on synthetic data
- [x] All six unit tests passed
- [x] PyTorch and Hugging Face Transformers installed and imported on macOS
- [x] Complete synthetic BERT fine-tuning, validation and test evaluation
- [x] Generate and commit synthetic comparative evaluation report
- [x] Verify separate saved-BERT inference CLI (December 17, 2026)
- [x] Prepare and test Version 2 audit module on synthetic data; document real-data protocol
- [x] Acquire PERSUADE 2.0 training release, confirm real input fields, data provenance, and split coverage
- [x] Execute real-data baseline and evaluate the internal test split
- [x] Execute real-data BERT fine-tuning on Apple MPS, select checkpoint by validation QWK and verify matched test fingerprint
- [x] Document aggregate comparative and ELL subgroup results
- [ ] Verify standalone Version 2 saved-model inference
- [ ] Verify complete local run configuration, upstream model revision/pinning and training provenance; independently reproduce if needed
- [x] V3 prompt, length/truncation, paired bootstrap and screened separate-release analysis
- [ ] Independent out-of-domain assessment and writer-level evaluation
- [x] Review supplied V3 aggregate results and fingerprint/checkpoint consistency for documentation; no raw essays or weights published
- [ ] Independently explain architecture, training, QWK, label reliability, and subgroup error interpretation

## Reference

Crossley, S. A., Baffour, P., Tian, Y., Franklin, A., Benner, M., & Boser, U. (2024). A large-scale corpus for assessing written argumentation: PERSUADE 2.0. *Assessing Writing, 61*, 100865. https://doi.org/10.1016/j.asw.2024.100865

This prototype is independent of any employer or assessment provider.
