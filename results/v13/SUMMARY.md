# results/v13/: the frozen V13 run (11 Dec 2026)

Tables and the report from `notebooks/v13/Project7_V13_Final.ipynb` (the models are in `models/v13/`). Protocol: TRAIN fits and chooses by hash-grouped CV; TEST sets thresholds at 1% benign false-alarm rate; VALIDATION is blind. **Quote Test B's five-seed numbers (`results/tests/B_shap_robustness/`), not V13's one-seed robustness file.**

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `final_project_report.md` | Auto-generated V13 report (77 KB): settings, tables, caveats. (387 rows) | Read for the V13 narrative. |
| `primary_validation_headline_metrics.csv` | THE headline table: per model, macro attack recall with 95% CI, benign false-alarm rate, macro average precision at the frozen threshold. HGB 0.905, RF 0.918, LightGBM 0.911. (10 rows) | Produced by the V13 notebook; also used for the report. |
| `primary_validation_by_family.csv` | Sample rows and predicted alert rate per attack family. (8 rows) | Produced by the V13 notebook; also used for the report. |
| `primary_validation_by_fine_label.csv` | The same per fine-grained attack label. (34 rows) | Produced by the V13 notebook; also used for the report. |
| `primary_validation_mirai_diagnostic.csv` | Detection rate of Mirai, the family never seen in TRAIN/TEST. (1 rows) | Produced by the V13 notebook; also used for the report. |
| `primary_validation_source_mix_weighted_not_realistic.csv` | Metrics weighted by the source mix. Not realistic traffic prevalence. (10 rows) | Produced by the V13 notebook; also used for the report. |
| `prevalence_evaluation_with_bootstrap_ci.csv` | Precision and alert load at different benign prevalences (for example 99% benign) with bootstrap 95% CI. Input for the business case (HGB precision about 0.48 at 99% benign). (80 rows) | Produced by the V13 notebook; also used for the report. |
| `hash_grouped_cv_algorithm_comparison.csv` | Model selection: per algorithm mean grouped-CV average precision, ROC-AUC, recall at 1% false alarms, training AP. HGB 0.993 against the baseline 0.953. (10 rows) | Produced by the V13 notebook; also used for the report. |
| `hash_grouped_cv_selected_configuration_per_algorithm.csv` | The configuration chosen for each algorithm. (9 rows) | Produced by the V13 notebook; also used for the report. |
| `hash_grouped_cv_all_candidate_completion_audit.csv` | All candidates tried, including ones that did not finish. (18 rows) | Produced by the V13 notebook; also used for the report. |
| `hash_grouped_cv_fold_results.csv` | Every fold of every repeat of every candidate. (162 rows) | Produced by the V13 notebook; also used for the report. |
| `hybrid_hash_grouped_cv_weight_selection.csv` | Hybrid model: score per mixing weight (selected 0.9). (3 rows) | Produced by the V13 notebook; also used for the report. |
| `hybrid_hash_grouped_cv_folds.csv` | Hybrid: per-fold results. (27 rows) | Produced by the V13 notebook; also used for the report. |
| `random_hash_kmeans_cv_ap_comparison.csv` | Average precision under random CV, hash-grouped CV and k-means-grouped CV (shows how much random splitting inflates scores). (10 rows) | Produced by the V13 notebook; also used for the report. |
| `train_cv_exact_vector_groups.csv` | Which exact feature-vector group each TRAIN row belongs to (used so duplicates never straddle CV folds). (22004 rows) | Produced by the V13 notebook; also used for the report. |
| `test_threshold_calibration_all_fpr_caps.csv` | Threshold per model at each false-alarm cap (0.1%, 0.5%, 1%), fitted on TEST. (30 rows) | Produced by the V13 notebook; also used for the report. |
| `test_threshold_sensitivity_with_validation_fpr.csv` | The TEST-calibrated thresholds and the false-alarm rate they give on VALIDATION. (30 rows) | Produced by the V13 notebook; also used for the report. |
| `strict_validation_dedup_filter_summary.csv` | How many validation rows exactly match a TRAIN or TEST vector. (1 rows) | Produced by the V13 notebook; also used for the report. |
| `strict_validation_metrics_and_full_validation_drop.csv` | Recall on the de-duplicated validation set against the full set (HGB drops only 0.24 points). (10 rows) | Produced by the V13 notebook; also used for the report. |
| `full_retained_split_exact_hash_overlap_audit.csv` | Exact vector overlaps between TRAIN, TEST and VALIDATION (43, 33, 23 unique hashes). (3 rows) | Produced by the V13 notebook; also used for the report. |
| `near_duplicate_nn_audit_full_validation.csv` | Nearest-neighbour distance between validation and training rows (near-duplicate check). (1 rows) | Produced by the V13 notebook; also used for the report. |
| `feature_leakage_screen.csv` | Per feature (TRAIN only): single-feature macro AUC, separation from random, invalid-flag AUC. Strong single-feature separation is reported, not removed (IAT later studied in Test B and C). (46 rows) | Produced by the V13 notebook; also used for the report. |
| `canonical_feature_schema.csv` | The 50 columns: declared data type and role (feature, label, helper). (50 rows) | Produced by the V13 notebook; also used for the report. |
| `pca_explained_variance.csv` | Variance explained per principal component. (2 rows) | Produced by the V13 notebook; also used for the report. |
| `robustness_nan_and_gaussian_noise_selected_and_anomaly.csv` | V13 robustness test on one seed and only 250 benign rows. **Do not quote**: use Test B. (6 rows) | Produced by the V13 notebook; also used for the report. |
| `all_models_colab_cpu_and_serialized_size.csv` | Per model: serialized size and time per record on Colab CPU. (10 rows) | Produced by the V13 notebook; also used for the report. |
| `benign_attack_balance_ratios.csv` | Benign and attack counts and shares per partition and sampling stage (the source is about 98% attacks; not realistic). (10 rows) | Produced by the V13 notebook; also used for the report. |
| `train_fine_label_counts.csv` | TRAIN: rows seen in the scan against rows retained in the reservoir, per fine label. (31 rows) | Produced by the V13 notebook; also used for the report. |
| `test_fine_label_counts.csv` | The same for TEST. (31 rows) | Produced by the V13 notebook; also used for the report. |
| `validation_fine_label_counts.csv` | The same for VALIDATION. (34 rows) | Produced by the V13 notebook; also used for the report. |
| `train_reservoir_retention_audit.csv` | TRAIN retention per label with family, class and truncation. (31 rows) | Produced by the V13 notebook; also used for the report. |
| `test_reservoir_retention_audit.csv` | The same for TEST. (31 rows) | Produced by the V13 notebook; also used for the report. |
| `validation_reservoir_retention_audit.csv` | The same for VALIDATION. (34 rows) | Produced by the V13 notebook; also used for the report. |
| `train_invalid_value_audit.csv` | TRAIN: per feature counts of NaN, infinite and float32-overflow values. (46 rows) | Produced by the V13 notebook; also used for the report. |
| `test_invalid_value_audit.csv` | The same for TEST. (46 rows) | Produced by the V13 notebook; also used for the report. |
| `validation_invalid_value_audit.csv` | The same for VALIDATION. (46 rows) | Produced by the V13 notebook; also used for the report. |
| `demo_alert_examples_no_ground_truth.csv` | Example alerts without labels (record index, model, threshold, score, status), meant for a demo. (200 rows) | Produced by the V13 notebook; also used for the report. |
| `offline_validation_alert_audit.csv` | The same kind of alerts with the ground truth, for offline checking only. (200 rows) | Produced by the V13 notebook; also used for the report. |
| `lofo_family_generalization.csv, lofo_model_summary.csv, multi_seed_stability_mean_std.csv, multi_seed_stability_per_seed.csv, optional_extra_shuffle_seed_scan_diagnostics.csv` | Five **empty** files (1 byte): these V13 experiments were not run. | Replaced by Test C (`results/tests/C_iat_lofo_seeds/`). |
