# Reorganisation map: where every file went

Done on 15 to 16 Dec 2026. Nothing was deleted except compiled build files (see the end). Identical files that were in two places (for example the V13 report and metadata inside both the V13 zip and the hand-over bundle) now exist once.

## 1. The repo as committed on 15 Dec (flat layout) → now

| Old path | New path | Changed? |
|---|---|---|
| `edge_sim.py`, `sk_compat.py` | `edge/` | `edge_sim.py` paths edited (section 3) |
| `c_export/`, `esp32/`, `tools/` | `edge/c_export/`, `edge/esp32/`, `edge/tools/` | `make_esp32_sketches.py`, `esp32_collect.py`, `build_testset.py` paths edited |
| `edge_testset/` | `data/edge_testset/` | no |
| `v13_models/` (5 models) | `models/v13/` (now all 10 models) | no; five identical |
| `dashboard_server.py`, `dashboard_pipeline.py`, `P7 IoT Alert Dashboard.html` | `dashboard/` | the two `.py` files edited (section 3); **HTML rewritten on 16 Dec** to read CSVs (no embedded data) |
| `Start P7 Dashboard.bat` | project root | edited (calls `dashboard\...`) |
| `edge_sim_out/` | `results/edge/latest/` | `build/` removed |
| `example_results/` | `results/edge/cloud_vm_full_run_12dec/` | no |
| `dashboard_validation/` | `results/edge/windows_selftest_15dec/` | `build/` removed |
| `README.md` (the edge guide) | `docs/EDGE_SIM_GUIDE.md` | banner added; a new project `README.md` is at the root |
| `PROJECT_STRUCTURE.md` (Arabic) | `docs/team/PROJECT_STRUCTURE_ar_before_reorganisation.md` | no |
| `.gitignore` | `.gitignore` | rewritten |

## 2. The version before the repo → now

| Old location | New path |
|---|---|
| V13 outputs zip: the 10 `.joblib`, `selected_thresholds*.json`, `project_metadata.json`, `dataset_source_manifest.json` | `models/v13/` |
| V13 outputs zip: all other CSVs and `final_project_report.md` | `results/v13/` |
| `P7_V16_cache.zip` (4 parquet files) | `data/cache/` |
| `Project7_V13_Final.ipynb`, `..._Evidence_EDA.ipynb`, `Project7_V15_SHAP_Robustness.ipynb` | `notebooks/v13/` |
| Hand-over bundle `notebooks_executed/` | `notebooks/tests/` |
| Hand-over bundle `results/A_smoke`, `A2_cache`, `B_shap_robustness`, `C_iat_lofo_seeds`, `D_edge` | `results/tests/` (same folder names) |
| Hand-over bundle `tooling/` | `tooling/` |
| Hand-over bundle `HANDOFF.md`, `reference/earlier_plan_and_status.md` | `docs/handoff/` |
| Hand-over bundle `reference/course_brief_CET433_text.txt`; `CET433_Project_Ideas_pages_1_2_9.pdf` | `docs/brief/` |
| `P7_edge_sim.zip` | its files are the `edge/`, `data/edge_testset/`, `results/edge/cloud_vm_full_run_12dec/` content above |
| `P7_V16_D_outputs.zip` | same files as `results/tests/D_edge/` |
| Runbook, Dashboard addendum, Assessment | `docs/team/` |
| The two `.xlsx` files | `docs/spreadsheets/` |
| Hand-over bundle `reference/v13_auto_generated_report.md` and `v13_project_metadata.json` | not copied: byte-identical to `results/v13/final_project_report.md` and `models/v13/project_metadata.json` |

## 3. Code edits made so the programs still find their files

| File | Edit |
|---|---|
| `edge/edge_sim.py` | Added `ROOT = HERE.parent`. Default `--testset` is now `ROOT/data/edge_testset`; default `--out` is now `ROOT/results/edge/latest` (it was the current folder's `edge_sim_out`); model search tries `ROOT/models/v13` first. Windows throttle severity edit from the repo is kept. |
| `edge/esp32/make_esp32_sketches.py` | Test set read from `data/edge_testset/` (`ROOT.parent`). |
| `edge/esp32/esp32_collect.py` | Default `--out` is `results/edge/esp32_out`. |
| `edge/tools/build_testset.py` | Docstring only. |
| `dashboard/dashboard_server.py` | Project root is the parent folder; serves only `dashboard/` (it used to serve the whole project folder); reads `results/edge/latest/` and `results/edge/esp32_out/`; state file in `dashboard/`. |
| `dashboard/dashboard_pipeline.py` | Calls `edge/edge_sim.py`, writes to `results/edge/latest/`, state file in `dashboard/`. |
| `dashboard/dashboard_server.py` (16 Dec) | Added read-only `/data/<path under results/>` (csv, json, png, md only; escapes give 404) and `/api/runs`. |
| `dashboard/build_dashboard_data.py` | **New** (16 Dec). Makes `results/dashboard/`. |
| `dashboard/build_dashboard_data.py`, page (17 Dec) | Added `figures.csv` (list of figures) with an existence check (11 checks), a clear message if `pyarrow` is missing; page gained figure sections and the limits box. |
| `tooling/check_per_ip_sealed_overlap.py` | **New** (17 Dec). Counts sealed-reserve overlap with the per-IP stream; run by you with the real sealed file. |
| `requirements.txt` | `pyarrow` added. |
| `results/per_ip/`, `results/dashboard/`, `notebooks/per_ip/` | **New** (16 Dec): the supplied per-IP outputs, the dashboard CSVs, and a placeholder folder for the missing notebook. |
| `Start P7 Dashboard.bat` | Calls `dashboard\dashboard_server.py` and `dashboard\dashboard_pipeline.py`. |

**Checked on Linux after the move** (with scikit-learn 1.6.1): `edge/edge_sim.py selftest` passed all required checks; `dashboard/dashboard_pipeline.py quick` passed (7 checks) and wrote `results/edge/latest/`; the dashboard server returned the page and the status JSON (edge: available, passed); regenerating the ESP32 sketches gave identical files; every `.py` file compiles. **Not tested:** Windows, the `.bat` file, the Colab notebooks (they are unchanged), the ESP32 on a board.

## 4. Removed

15 compiled build files (Windows `.exe`, `.pdb` and `.o`, 9.3 MB, 43% of the old repo) from `dashboard_validation/build/` and `edge_sim_out/build/`. `edge_sim.py` rebuilds them in `results/edge/latest/build/` on every run, and `.gitignore` now excludes them.
