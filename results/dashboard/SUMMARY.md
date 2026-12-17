# results/dashboard/: data for the dashboard threshold panels

Written by `dashboard/build_dashboard_data.py`; read by the dashboard page through the server (`/data/dashboard/...`). Source: the frozen HGB (`models/v13/histgradientboosting.joblib`) scoring `data/cache/validation_primary.parquet` (26,482 flows, sealed reserve never read), threshold 0.6609733700752258. Open `test_manifest.json` first (11 checks). Re-running overwrites these files.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `test_manifest.json` | The 11 build checks and their details; `overall_pass`. | Shown on the page as "Build check". |
| `dashboard_meta.json` | Model, threshold and its source, sample size (10,390 benign / 16,092 attack), the confusion matrix at the selected threshold, 15,415 alerts, family-average recall 0.8767 and flow-weighted recall 0.9515. | Read by the page (KPI notes). |
| `threshold_sweep.csv` | 191 rows, one per threshold (0.050 to 0.995 step 0.005, plus the exact selected threshold): total alerts, alerts per attack family, false alerts on benign, `is_selected`. | Drives the slider, KPI cards, bars and the false-alerts chart. |
| `family_totals.csv` | Flows per family in the sample (the denominators). | Read by the page. |
| `figures.csv` | The list of figures the page shows (group, path under `results/`, title, caption): SHAP plots and robustness/evasion curves from Tests B and C, size/speed from Test D. The build checks that every listed file exists. The edge-run figure `edge_sim_summary.png` is picked by the page from the selected run folder. | Read by the page (figure sections). |
| `top_alerts.csv` | 170 rows: the 120 highest-scoring flows plus the 50 highest-scoring benign flows (row number in the sample, score, fine label, family). Ties at equal score may appear in a different order than in the old embedded list. | Drives the top-alerts table. |
