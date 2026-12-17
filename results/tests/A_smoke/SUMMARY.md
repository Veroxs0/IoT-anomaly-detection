# Test A: smoke test

Proved the pinned dataset is reachable, all 10 models load, real rows score correctly (HGB ROC-AUC 0.9998 on a fresh 8,000-row stream), SHAP runs, and that free Colab has 12.7 GB RAM and 2 CPUs.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `test_manifest.json` | Pass or fail of every check, run time, machine information. **Open first.** | Source of the check counts above. |
| `model_load_report.csv` | One row per model: kind, candidate, load time, loaded ok. | Evidence that the models still load. |
| `smoke_model_scores_summary.csv` | One row per model: finite scores, ROC-AUC on the sample, ms per record, alert rate at the frozen threshold. | Quote for "the models still work". |
| `smoke_scores_sample.csv` | A saved sample of 2,000 rows with labels and the score of each model. | Reference. |
