# models/v13/: the frozen V13 run (11 Dec 2026)

Each `.joblib` is a Python dictionary: `{'algorithm', 'kind', 'model', 'candidate_name', ...}`. `kind` tells how to score a flow: `probability` uses `model.predict_proba(X)[:, 1]`; `anomaly` uses `-model.decision_function(X)`; `reconstruction` (the autoencoder) uses the mean squared reconstruction error; `hybrid` combines two scores. A flow is an alert when its score is at or above the model's threshold.

**To load them:** use **scikit-learn exactly 1.6.1**, and make the helper classes `FiniteValueEncoder` and the function `signed_log1p` exist in `__main__` first (`edge/sk_compat.py` defines them: `import sk_compat; sk_compat.register_in_main()`), then `joblib.load(path)`. `lightgbm.joblib` also needs the `lightgbm` package.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `histgradientboosting.joblib` | **The selected model**: HistGradientBoosting, learning rate 0.05, 63 leaves, 200 iterations, balanced class weights, all 46 features. Threshold 0.66097 (probability). | Used by Tests A to D, the dashboard, and the C export. 0.62 MB compressed (1.49 MB uncompressed). |
| `logistic_regression.joblib` | Baseline: Logistic Regression (C = 1.0). 2.8 KB. | Baseline in all comparisons. |
| `random_forest.joblib` | Random Forest, 80 trees, depth 22. 4.7 MB. Highest macro recall on validation (0.918). | Comparison model. |
| `extra_trees.joblib` | Extra Trees. 10.5 MB (the largest file). | Comparison model. |
| `lightgbm.joblib` | LightGBM. Needs the `lightgbm` package. | Comparison model. |
| `mlpclassifier.joblib` | Neural-network classifier (MLP). | Comparison model. |
| `isolation_forest.joblib` | Unsupervised Isolation Forest, 80 trees, max_samples 4096. Score is the negative decision function. | Unsupervised comparison. |
| `mlp_autoencoder.joblib` | Unsupervised autoencoder, MLPRegressor (64, 16, 64). Score is the reconstruction error. Unstable across seeds (std 0.05 to 0.11): do not rely on it. | Unsupervised comparison. |
| `anomaly.joblib` | A one-class anomaly detector. The dashboard doc calls it "One-Class SVM (anomaly)": **confirmed**: V13 candidate name is "One-Class SVM | nu=0.05" (`project_metadata.json`, `results/v13/final_project_report.md`). | Unsupervised comparison. |
| `hybrid.joblib` | Hybrid: supervised HistGradientBoosting score plus unsupervised Isolation Forest score, weight 0.9 chosen by hash-grouped CV on TRAIN. | Comparison model. |
| `selected_thresholds.json` | One number per model: the alert threshold fixed on TEST at 1% benign false-alarm rate. HGB = 0.6609733700752258. | Read by every test and the dashboard. Never tune these on VALIDATION. |
| `selected_thresholds_by_test_fpr_cap.json` | Thresholds for other false-alarm caps (0.1%, 0.5%, 1%). | Used by the V13 sensitivity tables. |
| `project_metadata.json` | Run settings: dataset id and revision, the 46 `feature_columns`, scan limits, retained rows, CV settings, selected model, threshold policy, headline metrics. | Read to get the feature order. |
| `dataset_source_manifest.json` | Dataset id, config, pinned revision, and the role of each partition (TRAIN fits, TEST calibrates, VALIDATION is blind). | Reference. |
