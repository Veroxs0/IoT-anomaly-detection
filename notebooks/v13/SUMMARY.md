# notebooks/v13/: Phase 1 notebooks

Source notebooks with no stored outputs. They need a fresh Google Colab runtime.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `Project7_V13_Final.ipynb` | 46 cells. Streams the pinned dataset, cleans features, builds a balanced reservoir, picks models with TRAIN-only hash-grouped CV, calibrates thresholds on TEST at a 1% benign false-alarm cap, evaluates blind on VALIDATION, exports everything. | Produced the V13 outputs zip, now `models/v13/` and `results/v13/`. Run again only if the protocol changes. |
| `Project7_V13_Evidence_EDA.ipynb` | 19 cells. Rebuilds tables and plots from the V13 outputs zip (no retraining). | Plots and tables for the report. |
| `Project7_V15_SHAP_Robustness.ipynb` | 21 cells. SHAP and multi-seed robustness plan. **Never executed**; Test B replaces it. | None. |
