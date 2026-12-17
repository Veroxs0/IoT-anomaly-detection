# Test B: SHAP, noise robustness, evasion

HGB explanations with TreeSHAP, noise on all features and on each feature alone (4 models × 4 severities × 5 seeds on all 26,482 validation rows), and an evasion test (an attacker moves the top-k features toward benign). **Findings:** IAT carries 57% of mean |SHAP| (top 5 features 83%); 5% noise on IAT alone raises the benign false-alarm rate from 1% to about 50% (HGB 50.7%, RF 47.4% with all features; LR 2.6%, IF 1.4%); moving the top 5 features cuts HGB recall from 0.905 to 0.482 (0.148 for 10).

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `test_manifest.json` | Pass or fail of every check, run time, machine information. **Open first.** | Source of the check counts above. |
| `case_explanations.md` | Plain-language story of 7 cases (false positives, false negatives, true positives, a Mirai case): which features pushed toward attack or benign. | Use in the report and the demo. |
| `shap_importance_raw_features.csv` | Mean absolute SHAP per original feature and its share of the total. | Source of "IAT = 57%". |
| `shap_importance_transformed.csv` | The same per transformed feature (value and invalid-flag parts). | Detail. |
| `shap_cases.csv` | The 7 explained cases: row in `validation_primary.parquet`, label, prediction, probability, threshold. | Ties to the waterfall figures. |
| `robustness_summary.csv` | Mean and standard deviation over 5 seeds per model, perturbation and severity; false alerts per 100k flows at 99% benign traffic. | **The numbers to quote for robustness.** |
| `robustness_all_runs.csv` | Every individual run behind the summary. | Detail. |
| `noise_one_feature_at_a_time.csv` | Noise on one feature at a time, per model: false-alarm rate and recall. Shows the brittleness comes from IAT alone (every other single feature at most 1.1%). | Diagnostic. |
| `evasion_results.csv` | Evasion test: recall and false-alarm rate as the top-k features are moved toward benign values (upper bound for an unconstrained attacker). | For the limitations section. |
| `figures/shap_global_beeswarm.png, figures/shap_global_bar_raw_features.png` | Global SHAP views. | Report figures. |
| `figures/shap_dependence_*.png` | Dependence plots for IAT, rst_count, flow_duration, Header_Length, urg_count. | Report figures. |
| `figures/shap_waterfall_*.png` | One waterfall per explained case (FP highest score, FP typical, FN lowest score, FN Recon closest to threshold, TP near threshold, TN near threshold, Mirai TP). | Demo and report figures. |
| `figures/robustness_curves.png, figures/evasion_curves.png` | Noise and evasion curves. | Report figures. |
