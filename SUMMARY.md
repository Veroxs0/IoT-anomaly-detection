# Project 7: folder summary (start here)

Every folder has its own `SUMMARY.md` that explains each file in it: how it works, what it outputs and where. This page is the map.

**How the pieces connect**

```
data/cache  ──►  notebooks/tests (A2 makes it, B, C, D use it)  ──►  results/tests
models/v13  ──►  notebooks/tests, edge/edge_sim.py, dashboard     ──►  results/edge
data/edge_testset ──► edge/edge_sim.py + edge/esp32 sketches       ──►  results/edge/latest
results/edge/latest ──► dashboard/ (status strip)
notebooks/v13 (Phase 1) ──► produced models/v13 + results/v13 (the frozen V13 run, 11 Dec 2026)
```

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `README.md` | What the project is, what happened, how to set up and run everything, known problems, what is still to do. | Read first. |
| `TIMELINE.md` | Order of events with the evidence for each date. | Read for the history (Git has only one commit). |
| `DIFFERENCES.md` | What was in the version before this repo and what the repo added or dropped. | Read to understand why files moved or changed. |
| `requirements.txt` | Python packages. `scikit-learn` is pinned to exactly 1.6.1 because the frozen models only load with that version. | `pip install -r requirements.txt` inside the virtual environment. |
| `Start P7 Dashboard.bat` | Windows launcher. Needs the `.p7env` virtual environment. Starts `dashboard/dashboard_server.py`, opens the browser, then runs `dashboard/dashboard_pipeline.py` (`quick`, or `full` if you pass `full`). | Dashboard at http://127.0.0.1:8080/; edge results written to `results/edge/latest/`. |
| `.gitignore` | Keeps out the virtual environment, caches, compiled `.exe/.pdb/.o` build files (they were 43% of the old repo), `dashboard_state.json`, and the large per-flow `raw/` timing files. | n/a |
| `docs/` | Written documents: team runbook, dashboard addendum, assessment, hand-over, course brief, spreadsheets. | See `docs/SUMMARY.md`. |
| `data/` | Data files: the 4 cached samples and the 3,000-flow edge test set. The raw dataset itself is not stored (it is streamed from Hugging Face). | See `data/SUMMARY.md`. |
| `models/` | The 10 frozen V13 models and their thresholds. | See `models/SUMMARY.md`. |
| `notebooks/` | Phase 1 notebooks (V13, V15) and the Phase 2 test notebooks A to D. | See `notebooks/SUMMARY.md`. |
| `tooling/` | The code that builds and runs the test notebooks. Developer use. | See `tooling/SUMMARY.md`. |
| `edge/` | The edge-device simulator, C export of the model, ESP32 sketches. | See `edge/SUMMARY.md`. |
| `dashboard/` | Local dashboard: server, pipeline runner, page. | See `dashboard/SUMMARY.md`. |
| `results/` | Everything the models, tests and simulator produced. | See `results/SUMMARY.md`. |
