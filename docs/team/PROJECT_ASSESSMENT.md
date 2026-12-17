# IoT Anomaly Detection — Project Assessment

**Assessment date:** 15 December 2026  
**Overall rating:** **7.5 / 10** — a thoughtful, well-audited experimental ML project with strong offline results, but not yet a deployable or independently validated SME security product.

## 1. What this project is

This project evaluates machine-learning-based anomaly/attack detection for IoT and smart-device traffic. It uses the `lacg030175/CIC-IoT-2023-neto-full` Hugging Face dataset (`random_3way` configuration), pinned in the saved run to revision `bc3fc53b0537cf558f404cf379434b925d14233a`.

The core approach is:

1. Stream a bounded sample of the supplied train/test/validation partitions.
2. Clean numeric features, impute missing values inside model pipelines, and add invalid-value flags.
3. Build a balanced training reservoir.
4. Select a model using TRAIN-only repeated, exact-feature-hash grouped cross-validation.
5. Calibrate alert thresholds on TEST only at defined benign false-positive-rate (FPR) caps.
6. Report frozen-threshold performance on VALIDATION.
7. Provide evidence exploration, explainability, and robustness notebooks.

## 2. Repository inventory

| File | Purpose | Status |
|---|---|---|
| `Project7_V13_Final.ipynb` | Main Colab training, selection, calibration, evaluation, export workflow | 46 cells; source notebook, no stored outputs |
| `Project7_V13_Evidence_EDA.ipynb` | Rebuilds tables/plots from the V13 output archive | 19 cells; source notebook, no stored outputs |
| `Project7_V15_SHAP_Robustness.ipynb` | Reconstructs V13 model/data context, then runs SHAP and multi-seed robustness analysis | 21 cells; source notebook, no stored outputs |
| `project7_v13_outputs_20261211_225344.zip` | V13 metrics, trained serialized models, audits, report, and CSV artifacts | Produced run evidence |
| `loT anomaly detection.zip` | Archive of the four items above | Distribution/archive copy |

The project does **not** currently include a conventional source package, command-line or web inference service, automated CI, dependency lock file, deployment configuration, or a root README.

## 3. Evidence from the saved V13 run

### Data and protocol

- Configured streamed-row budget: **2,200,000** rows: 1,000,000 TRAIN, 600,000 TEST, and 600,000 VALIDATION.
- Retained rows after reservoir sampling: 50,693 TRAIN, 33,643 TEST, and 35,310 VALIDATION.
- The source scan is heavily attack-dominated (VALIDATION: **97.691% attack**); the report correctly warns that this is not realistic SME traffic prevalence.
- The retained balanced training set ended at **49.316% benign**, rather than its intended 40%; this is reported rather than hidden.
- 46 numeric input features are used. Missing/invalid numeric values are handled in a train-fitted pipeline.
- Mirai is filtered for the principal experiment and handled as a special diagnostic. This is a sound attempt to avoid overstating held-out-family results.

### Model selection and headline results

- Primary selection: repeated 3-fold exact-vector-hash `StratifiedGroupKFold`, repeated three times, on TRAIN only.
- Selected model: **HistGradientBoosting** (`learning_rate=0.05`, `max_leaf_nodes=63`).
- Selected model grouped-CV average precision: **0.99308**; training AP: **1.00000**.
- Frozen primary threshold: **0.660973**, calibrated using TEST at a 1% benign-FPR cap.
- Blind VALIDATION result for the selected model: **90.54% macro attack recall** (95% CI 89.25%–91.71%), **0.9913% benign FPR**, and **0.99447 macro-weighted average precision**.
- Random Forest had higher macro attack recall (**91.84%**) and LightGBM had slightly higher macro AP (**0.99453**) on validation, but the chosen HGB model was selected without using validation, which preserves evaluation discipline.

### Robustness and leakage checks

- Strict validation de-duplication reduced HGB macro recall by only **0.24 percentage points** (90.54% to 90.30%), so this specific duplicate-vector sensitivity check did not flag HGB.
- Exact feature-vector overlaps still exist across retained splits: 43 TRAIN–TEST, 33 TRAIN–VALIDATION, and 23 TEST–VALIDATION unique hashes. They were audited, not removed.
- In the saved small robustness sample, setting 5% of feature cells to missing lowered HGB macro recall slightly (90.54% to 90.09%) but created a 7.2% benign FPR in that sample. 5% multiplicative Gaussian noise produced a 54% benign FPR. This is an important deployment warning.

## 4. Advantages

- **Good experimental separation.** Model selection, threshold calibration, and final validation are explicitly separated into TRAIN, TEST, and VALIDATION roles.
- **Reproducibility is taken seriously.** The dataset revision is pinned and saved; output tables and metadata are exported; trained models are serialized.
- **Leakage awareness is unusually strong for a notebook project.** The project audits feature leakage, exact duplicate vectors, invalid values, class/family consistency, and overlap across partitions.
- **Appropriate metrics for imbalanced detection.** It uses average precision, macro attack recall, FPR caps, confidence intervals, per-family/fine-label views, and prevalence projections rather than relying only on accuracy.
- **Honest reporting.** The notebooks explicitly state that random row splits do not prove device/session independence, that source prevalence is unrealistic, and that synthetic robustness is not production drift.
- **Breadth of model baselines.** It compares linear, tree, neural, unsupervised, and hybrid approaches instead of presenting one unchallenged model.
- **Explainability and robustness direction.** V15 adds SHAP-based interpretation and multi-seed perturbation testing while keeping the trained model and TEST-calibrated thresholds frozen.
- **Practical memory controls.** Streaming, bounded shuffle/reservoir logic, and RAM guards make the work feasible in Colab.

## 5. Disadvantages and risks

### Scientific and data risks

- **No true deployment-like generalization test.** The source split is row-random and lacks trustworthy device, site, capture-session, and time identifiers. Hash grouping protects only against exact repeated feature vectors; it cannot establish temporal, device, or cross-network generalization.
- **No external validation.** All reported results come from one CIC-IoT dataset family. A result on real SME traffic, different devices, or later attacks could be materially worse.
- **Training/evaluation sampling is bounded.** The project evaluates retained reservoirs, not the full dataset. Streaming with a bounded shuffle buffer is not a uniform full-partition sample.
- **Natural prevalence remains uncertain.** At realistic low attack prevalence, even a roughly 1% benign FPR can create many alerts. The project computes projections, but does not validate them against a real SME baseline.
- **Robustness result is concerning.** Small feature perturbations caused a large false-alert increase in the archived robustness experiment. The V15 notebook improves the methodology, but it has no saved execution outputs in this repository.
- **Several features show strong single-feature separation.** The training-only leakage screen correctly reports this rather than silently removing features, but it merits domain review to rule out collection artifacts or label-correlated fields.
- **“Sealed reserve” is not independent.** It is a subset of the same validation partition, as the notebooks correctly disclose.

### Engineering and product risks

- **Not deployable as provided.** There is no packaged inference pipeline, API, agent, container, monitoring, alert queue, authentication model, or hardware benchmark.
- **Colab dependence.** The main workflow assumes a fresh Google Colab runtime and interactive upload/download steps. This limits repeatability in CI or production.
- **Dependencies are not locked.** The notebook specifies version ranges, not a fully reproducible lockfile/environment image.
- **No automated test runner in the repository.** Some smoke tests live inside the notebook, but there is no visible `pytest` suite or CI execution record.
- **Notebook-only maintenance cost.** Long notebooks are harder to review, reuse, diff, test, and operate than a small Python package with configuration and tests.
- **Performance claims must stay limited.** The archived timing benchmark is Colab CPU timing, not Raspberry Pi, gateway, or network-edge performance.

## 6. Rating rationale

| Area | Score | Reason |
|---|---:|---|
| ML methodology and evaluation discipline | 8.5 / 10 | Strong split roles, grouped CV, threshold freezing, audit tables, and careful caveats |
| Offline model performance | 8.0 / 10 | High validation AP and strong macro recall at approximately 1% benign FPR |
| Reproducibility and evidence | 7.5 / 10 | Pinned data revision and rich exported artifacts, but no lockfile/CI and notebooks have no stored outputs |
| Robustness and generalization evidence | 5.5 / 10 | Good intent and diagnostics, but one dataset, random row partitions, and concerning noise sensitivity |
| Engineering readiness | 4.0 / 10 | Experimental notebooks and model artifacts only; no deployable service or operational controls |
| Documentation and usability | 6.0 / 10 | The notebooks are well explained, but a root README and run/deploy guide are missing |

The **7.5/10** overall score rewards the project’s careful experimental practice and evidence trail, while withholding a production-grade score until external, temporal/device-level testing and deployment engineering are complete.

## 7. Highest-value next steps

1. Evaluate the frozen model on at least one external, time-separated, or real SME capture with device/session-aware splits.
2. Run and archive the V15 multi-seed SHAP/robustness notebook outputs; investigate why small noise sharply raises HGB false alerts.
3. Turn the preprocessing plus selected HGB model into a versioned inference package with a single `predict` interface and schema validation for all 46 features.
4. Add `requirements.txt` or a lockfile, unit tests outside notebooks, and CI that runs smoke tests against a small fixture dataset.
5. Build a small deployment benchmark on the intended gateway/device and measure throughput, memory, startup time, latency, and alert volume at realistic benign prevalence.
6. Add a README explaining installation, input schema, model limitations, how to reproduce V13, and how to interpret alert thresholds.
7. Add monitoring for feature drift, missing-feature rates, alert rate, latency, and periodic threshold/model review.

## 8. Bottom line

This is a **strong academic/proof-of-concept anomaly-detection project**. Its biggest strength is not merely the high metric values; it is the care taken to separate evaluation stages and disclose limitations. Its biggest weakness is the gap between an offline CIC-IoT experiment and a secure, robust system operating on real SME IoT networks. Treat the current model as a well-documented research baseline, not as production-ready detection software.

## Assessment scope

This assessment is based on static inspection of all three notebooks and the saved V13 output archive. The live training/streaming workflow, serialized models, and V15 notebook were not executed in this local review. Therefore, notebook intent and archived run claims are distinguished from independently re-run results.
