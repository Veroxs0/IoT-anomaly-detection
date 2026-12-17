# Project 7: timeline

How the project got to its current state. Git has only one commit, so each entry says **where the evidence comes from**.

**Read this first**
- *(manifest)* = the `finished_at` value written by a test. Each machine writes its own clock (Colab, a cloud workspace, a Windows laptop), so the order is reliable and the exact hours are approximate.
- *(doc)* = a date written inside one of the team's documents: `PROJECT7_Documentation_and_Runbook.md` (written 12 Dec), `PROJECT7_Dashboard_and_Alerts_per_IP_Documentation.md` (written 14 Dec), `PROJECT_ASSESSMENT.md` (15 Dec).
- *(upload)* = the time a file reached the assistant. *(conversation)* = from the working conversation, no file timestamp.
- **unknown** means nobody could date it. **Inferred** means it fits the evidence but nobody has confirmed it.

---

## Before Phase 2 testing

| When | What happened | Evidence |
|---|---|---|
| unknown | CET433 brief received: Project 7 "IoT and Smart-Device Anomaly Detection for SMEs", Phase 2 worth 12 marks | brief PDF (pages 1, 2, 9) |
| unknown | Phase 1 and the V13 / V15 notebooks written by the team: `Project7_V13_Final.ipynb`, `Project7_V13_Evidence_EDA.ipynb`, `Project7_V15_SHAP_Robustness.ipynb` (V15 was never run) | files |
| 11 Dec, 22:53 | V13 outputs zip created (10 fitted models, thresholds, audits) | file name `project7_v13_outputs_20261211_225344.zip` |

**V13 protocol (fixed from here on):** hash-grouped CV on TRAIN only; threshold set on TEST at a 1% benign false-alarm cap; VALIDATION blind; 25% sealed reserve (8,828 rows) never scored; Mirai only in VALIDATION.

## Phase 2, Step 1 and 2: Tests A to D (12 Dec)

The team supplied the notebooks, the brief and the V13 outputs and asked how far Phase 2 was from done (answer: about 55 to 60% secured). Constraints set: free Colab, no GitHub, one ESP32-WROOM, laptops only. Every test had to write a `test_manifest.json`.

| When (manifest) | Test | Where it ran | Result |
|---|---|---|---|
| 12 Dec, 07:16 | **A: smoke test** | Colab | PASS 37/37, 5.7 min |
| 12 Dec, 08:20 | **A2: data cache** (all 10 models reproduce V13 with difference 0.0) | Colab | PASS 30/30, 46.6 min |
| 12 Dec, 10:27 | **B: SHAP, noise, evasion** | cloud workspace | PASS 30/30 |
| 12 Dec, 12:59 | **C: IAT, unseen families, seeds** | cloud workspace | PASS 10/10 |
| 12 Dec, 13:39 | **D: edge benchmark** (server, 1 thread) | cloud workspace | PASS 9/9 |

**116 checks passed, 0 failed.** Mistakes found and fixed on the way: a Colab `datasets` version clash (the install cell now restarts the session), a wrong size check in Test D (HGB is 1.49 MB uncompressed, 0.62 MB compressed), a C float literal bug in the exporter, and V13's "false-alarm rate 0.000" which came from only 250 benign rows (it is 0.99% on all 10,390).

Main findings: IAT carries about 57% of the model's attention; 5% noise on IAT alone lifts benign false alarms from 1% to about 50%; the post-hoc no-IAT variant cuts that to about 4% for 0.905 to 0.822 recall; unseen-family detection is Recon 0.64, Spoofing 0.58, BruteForce 0.25, Web-based 0.76 (DDoS and DoS about 1.00 only because a sibling flood family stays in training); the HGB exports to about 225 KB of C code with the same alerts as scikit-learn.

## Hand-over, edge kit, runbook (12 to 14 Dec)

| When | What | Evidence |
|---|---|---|
| 12 Dec | Hand-over bundle, status file and summary spreadsheet written so another AI or teammate could continue | files |
| 12 Dec | Demo discussed; two questions (where the team presents; may the sealed reserve count as "unseen") **never answered**; the team postponed the demo and finished Step D first | *(conversation)* |
| 12 Dec, 15:35 | A full `edge_sim.py all` run on a cloud VM (24 checks, 10.2 min, all pass) = `example_results/` | manifest |
| 12 Dec, 17:51 | `P7_edge_sim.zip` (laptop edge simulator with six device profiles, C export, three ESP32 sketches) reaches the assistant | *(upload)* |
| 12 Dec | **Runbook written** ("Belal part"). It already reports results from the team's **Windows laptop** (8 logical CPUs, Python 3.13): C model 9.6 µs per flow, simulated ESP32 about 0.50 ms per flow, and the known issue that the three CPU-throttle checks **fail on Windows** so that `edge_sim.py all` ended with `overall_pass: false` | Runbook, sections 4 and 5 |
| 12 Dec | **Team decision: the ESP32 will not be flashed.** The edge evidence is the *simulated* ESP32 plus the simulated Pi profiles, all from the laptop simulator. The ESP32 sketches are described as "unused" | Runbook sections 1 and 11 |
| 12 Dec | The edge kit was most likely built by **another AI session working from the hand-over bundle** (the runbook cites the bundle and calls the author "the assistant"). **Inferred, please confirm** | Runbook; no file proves it |
| 13 to 14 Dec | **Alert dashboard built in four versions** by an AI assistant in its own sandbox: v1 alert counts and a threshold slider; v2 added per-device alerts and a cost case; v3 **removed** both because the 8 devices were randomly assigned and the cost inputs were unsourced; v4 added per-IP alerts from a new Colab notebook (`CIC_IoT_2023_alerts_per_ip.ipynb`, a separate benign-baseline detector with IAT excluded, **simulated** IPs) plus fixes to the warnings and labels. Shown as a hosted page and a file `p7_alert_dashboard.html` | Dashboard doc, section 7 |
| 14 Dec | **Dashboard and per-IP addendum written.** It records that the dashboard is a static page with precomputed data, scored once with the frozen HGB at threshold 0.661 (TN 10,287 / FP 103 / FN 780 / TP 15,312), that the per-IP panel is simulated, double-counted and from another detector, and that the notebook copy was never executed (no `run_manifest.json` on record) | Dashboard doc |
| 14 Dec | The edge table on the dashboard was taken from a PowerShell log of `python edge_sim.py all` on the team's laptop (`p7env_PS_DSUTNetworkProjectMy_wor.txt`, **not supplied**) | Dashboard doc, step 4 |
| 15 Dec | **Project assessment written: 7.5 / 10.** It inspected only the three notebooks and the V13 zip, so its "no README, no tests, no hardware benchmark" remarks describe the project before Phase 2 | `PROJECT_ASSESSMENT.md` |

## Repo (15 Dec)

| When | What | Evidence |
|---|---|---|
| 15 Dec, before 11:00 | Team re-uploaded `P7_edge_sim.zip` as "step D done"; the assistant read the code (did **not** run it) and explained `keeps_up` | *(conversation)* |
| 15 Dec, 19:31 | Self-test on the teammate's laptop: 13 checks, 0 failed, **3 warnings** (throttle). This is the version of `edge_sim.py` where the throttle checks are `warn` on Windows. It is a **re-run**, not the first laptop run | `dashboard_validation/test_manifest.json` |
| 15 Dec, 19:58 | Quick pipeline run (C model only): 7 checks, all pass | `edge_sim_out/test_manifest.json` |
| 15 Dec, 20:23 | Single commit: "Initial commit: IoT anomaly detection edge project" | `git log` |
| 15 Dec, about 21:30 | The assistant read the repo. Found: it has a local server/pipeline/`.bat` wrapper and an HTML page, but **not** the training code, Tests A to D, the runbook, the dashboard doc, or the per-IP notebook and CSV; the repo's HTML contains **none of the warnings** that the 14 Dec doc says the dashboard carries (see DIFFERENCES.md, section 4) | *(conversation)* |
| 16 Dec | **Per-IP outputs supplied** (`alerts_per_ip.csv`, `mirrored_flows_with_ips.csv`, `run_manifest.json`, `top_ips_by_alerts.png`); the manifest shows the notebook ran on **12 Dec 19:02 UTC** with 10/10 checks, K = 6, 49,645 streamed flows. **Dashboard made data-driven:** the page no longer holds data; it reads `results/dashboard/*.csv`, `results/per_ip/*`, `results/v13/*` and `results/edge/*/edge_sim_results.csv` through the server's read-only `/data/` endpoint; warnings restored. |
| 17 Dec | Team confirmed the dashboard in the repo is the current version (no other dashboard file exists). **Added to the dashboard:** figure sections (SHAP, robustness, evasion, size/speed, edge summary) listed in `results/dashboard/figures.csv`, and a rebuilt "Limits to state in the defense" box computed from the test CSVs. `anomaly` confirmed as a One-Class SVM from the V13 metadata. `pyarrow` added to `requirements.txt` after the build script failed without it on the team laptop. Per-IP overlap with the sealed reserve estimated, script written. |
| 15 Dec, 21:34 | README, TIMELINE, DIFFERENCES written | *(conversation)* |
| 15 Dec, 22:03 to 16 Dec | **Repo reorganised** into `docs/ data/ models/ notebooks/ tooling/ edge/ dashboard/ results/`, with a `SUMMARY.md` in every folder; all pre-repo material added; compiled build files removed; code paths edited and re-tested on Linux | `docs/REORGANIZATION_MAP.md` |
| 15 Dec, 21:50 | The team uploaded the full pre-repo set (all zips, the three notebooks, both spreadsheets, runbook, dashboard doc, assessment). Notebooks, spreadsheet and zips are **byte-identical** to the assistant's own copies | checksums |

## Open decisions

1. Where the team presents (online or in person) and the demo format.
2. Whether the sealed reserve may count as "unseen data". The runbook says the cleanest option is to use it once; this is still undecided.
3. Headline unseen family (recommended: Recon, with Spoofing second).
4. Final-model story (V13 HGB with all 46 features as the protocol result; no-IAT as the post-hoc robustness improvement).
5. Deadline or defence date, and who presents what.
6. Whether the ESP32 stays unflashed (the 12 Dec team decision) or is run after all. The repo's README still has the flashing steps.

## Still to do

- Demo: the dashboard exists but does **not** take uploaded flows, show SHAP for a chosen alert, or have a cost box. Cost assumptions are still unsourced.
- Business case, written report (10 to 15 pages), oral preparation.
- Put the evidence and the team's documents into the repo, or link them.
- Send the notebook `CIC_IoT_2023_alerts_per_ip.ipynb` if it can be found (the per-IP CSVs, manifest and figure were supplied on 16 Dec; the dashboard file is no longer needed).
- Run `tooling/check_per_ip_sealed_overlap.py` with the real sealed file (estimated 650 to 750 overlapping rows; not measured).
