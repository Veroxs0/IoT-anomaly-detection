# What is different: the version before the repo vs. this repo

> **Note (16 Dec 2026): the repo was reorganised after this file was written.** Paths below name files as they were in the repo committed on 15 Dec (flat layout). The new locations are in [docs/REORGANIZATION_MAP.md](docs/REORGANIZATION_MAP.md). The reorganisation also brought in the pre-repo material that this file says was missing: Tests A to D, the data cache, the other five V13 models and tables, the notebooks, the hand-over and the team documents. What is **still** missing: `p7_alert_dashboard.html` (the 14 Dec dashboard), the per-IP notebook and CSV, the PowerShell edge log, and the sealed reserve.

Two versions are compared:

| Name | What it is |
|---|---|
| **Before the repo** | Everything the team sent on 15 Dec 21:50 and earlier: V13 notebooks and outputs; Tests A, A2, B, C, D (notebooks, executed copies, results, cache); the hand-over bundle; `P7_edge_sim.zip`; the two spreadsheets; the Runbook (12 Dec); the Dashboard and per-IP addendum (14 Dec); the Assessment (15 Dec) |
| **This repo** | `Veroxs0/IoT-anomaly-detection`, one commit, 15 Dec 20:23 |

How it was checked: the repo was cloned and compared with the uploaded files (checksums for models, zips, notebooks and spreadsheets; `diff` for code). All pre-repo zips, notebooks and spreadsheets are byte-identical to the assistant's own copies. Nothing in the repo was run by the assistant; statements about behaviour come from reading code and result files.

**Not supplied, so not compared:** `p7_alert_dashboard.html` (the 14 Dec dashboard; its hosted link could not be opened; **the team says on 17 Dec that the dashboard in the repo is the current version**, so it is no longer needed), `CIC_IoT_2023_alerts_per_ip.ipynb`, `Handout_of_the_project_for_you_to_continue.zip` (assumed to be the hand-over bundle), and the PowerShell log `p7env_PS_DSUTNetworkProjectMy_wor.txt`. **Supplied on 16 Dec:** the per-IP outputs (`alerts_per_ip.csv`, `mirrored_flows_with_ips.csv`, `run_manifest.json`, `top_ips_by_alerts.png`), now in `results/per_ip/`.

---

## 1. In one table

| Topic | Before the repo | This repo |
|---|---|---|
| Training / V13 notebooks | three notebooks + V13 outputs zip | **not included** |
| Tests A, A2, B, C, D (116 checks) | notebooks, executed copies, results, data cache | **not included** |
| Edge simulator, C export, ESP32 sketches | `P7_edge_sim.zip` (12 Dec) | same files; one code change (section 3) |
| ESP32 | Team decision 12 Dec: **not flashed**; edge evidence is the *simulated* ESP32 plus simulated Pi profiles | README still tells you to flash; no decision recorded |
| Dashboard page | `p7_alert_dashboard.html`, four versions, documented as having warnings and a Defense-notes panel (the repo's copy, which the team says is current, had neither) | `P7 IoT Alert Dashboard.html`: same panels **minus** Defense notes and **minus every warning** (section 4) |
| Dashboard server, pipeline runner, `.bat` | none (a static page opened in a browser) | **new** |
| Per-IP detector notebook and CSV | `CIC_IoT_2023_alerts_per_ip.ipynb`, `alerts_per_ip.csv` (simulated IPs, disclosed) | notebook **still missing**; the CSV and manifest were supplied on 16 Dec (`results/per_ip/`); the repo's HTML had the table embedded without warnings, now read from the CSV |
| Written documentation | Runbook, Dashboard addendum, Assessment, hand-over `HANDOFF.md`, two spreadsheets | edge README + Arabic `PROJECT_STRUCTURE.md`; now README, TIMELINE, DIFFERENCES |
| Windows throttle self-test | `edge_sim.py all` ended `overall_pass: false` (3 failed checks), listed as known issue 1 | the three checks are **warnings** on Windows, so `overall_pass` is true |
| Laptop results | Windows laptop `all` run (12 Dec; log not supplied) | `dashboard_validation/` (self-test) and `edge_sim_out/` (quick, C only), both 15 Dec |
| Models | V13 models | byte-identical (all five checksums match) |

## 2. What this repo adds

1. **A local launcher for the dashboard**: `dashboard_server.py`, `dashboard_pipeline.py`, `Start P7 Dashboard.bat`. The page gets a live status strip (pipeline state, edge pass/fail, number of runs, ESP32 state, refreshed every 15 seconds).
2. **A `.gitignore`**, an Arabic file map, and two fresh result folders from the Windows laptop.
3. **A version that can be cloned.** The earlier work lived in zips, one hosted page and a Drive cache.

## 3. What changed between the edge kit and this repo (verified)

| File | Change |
|---|---|
| `edge_sim.py` | One edit: the three CPU-share self-test checks are `warn` instead of `fail` when `os.name == 'nt'`, with a comment. Nothing else in the 42 KB file differs |
| `README.md` | A "Dashboard workflow" section added. The original is kept as `docs/EDGE_SIM_GUIDE.md` |
| `c_export/`, `esp32/`, `edge_testset/`, `sk_compat.py`, `v13_models/` | unchanged |

Note on the Windows edit: it **does not fix** the throttle (requested 0.5 / 0.2 / 0.1 of a core, achieved 0.015 / 0.861 / 0.917). It only stops that failure from marking the whole run as failed. This is disclosed in the code comment, and it resolves the runbook's "get the fixed version" instruction in a defensible way, but the report must still say Python "Pi-like" rows on Windows are not an emulation.

## 4. Problems in the repo that the pre-repo documents had already solved

1. **The repo's dashboard had none of the warnings (fixed 16 Dec).** The 14 Dec addendum says the page carries a per-IP warning, an edge caution, a relabelled anomaly row and a Defense-notes panel; the committed HTML had none. The rewritten page restores the per-IP warning (from the manifest), the edge caution (assumed/estimated, Windows throttle unreliable), the three-recall-numbers note and "never choose a threshold here". **Defense notes:** the original text was not supplied, so the page has a rebuilt "Limits to state in the defense" box (six bullets, numbers computed from the Test B, Test C and V13 CSVs, wording aligned with runbook sections 5 and 6). The `anomaly` row is confirmed as a One-Class SVM (V13 candidate "One-Class SVM | nu=0.05"); the page shows the candidate name from the CSV. **Figures:** the page now also shows the SHAP, robustness, evasion, size/speed and edge-summary figures that match its panels.
   - Likely cause: the repo holds a different build from the one the doc describes (earlier than the "4 fixes", or edited afterwards). I cannot tell which without `p7_alert_dashboard.html`. **Send it, and I will diff the two.**
2. **Per-IP data.** The dataset has no IP addresses. The team's doc already says so (simulated layout: 100 devices on `192.168.1.x`, 5 Mirai bots, 8 cloud servers on `198.51.100.x`, 6 attackers on `203.0.113.x`; documentation ranges). The repo's table shows the same IPs without that label. It is also double-counted (each alert appears at source and destination) and comes from a different detector, not HGB.
3. **The per-IP stream may overlap the sealed reserve (not measured).** The doc says nobody checked. The supplied files cannot show it (no feature columns). Estimate from the V13 scan counts: about 650 to 750 sealed rows (1.5%) in the stream. Run `tooling/check_per_ip_sealed_overlap.py` with the real sealed file to get the count; keep the sentence in the demo script until then.
4. **Three recall numbers exist** (the doc's known issue 3): HGB 0.905 (macro over fine labels, the V13 headline), 87.7% (average of seven families at the selected threshold, shown on the dashboard card), 95.2% (flow-weighted, 15,312 of 16,092). Always say which one you mean.
5. **The dashboard now reads CSVs instead of embedded data (16 Dec).** `dashboard/build_dashboard_data.py` makes `results/dashboard/*.csv` from the frozen HGB; the sweep rows are identical to the old embedded ones. The slider is for explanation, never for picking a threshold.
6. **Two different laptop runs sit in the repo and disagree on speed.** The dashboard's embedded edge table (from the earlier full log) gives the C full model on `laptop_full` as 0.0101 ms per flow; the checked-in quick run (`edge_sim_out/`, 1,000 flows) gives 0.0202 ms. The runbook says 9.6 µs. Quote one run and name it.
7. **Pi Zero 2 C p99 of 104.9 ms** (average 0.21 ms) is unexplained in the dashboard doc; check before quoting.
8. **The repo's README says to flash the ESP32** while the team decided not to. Decide and make the two agree.

## 5. What the repo does not contain (keep with the team, add or link)

| Item | Why it matters |
|---|---|
| Notebooks A, A2, B, C, D and executed copies; `results/` folders | evidence for the 116 checks and the SHAP/IAT/unseen-family claims |
| The data cache (`P7_V16_cache.zip`, about 12 MB) | re-runs in minutes instead of a 47-minute dataset scan |
| Runbook, Dashboard addendum, Assessment | the team's own record of results, limits and wording to use or avoid |
| `HANDOFF.md`, hand-over bundle | it does not yet mention `edge_sim.py`, the dashboard or the per-IP notebook; update it |
| The two spreadsheets | one-page views for the report and oral |
| Per-IP notebook, CSV, and the 14 Dec dashboard HTML | see section 4 |

## 6. Do the numbers agree?

Where they overlap, yes:

| Measure | Before the repo | In the repo |
|---|---|---|
| HGB, C export flash | about 225 KB (Test D); about 226 KB (runbook) | 225,662 bytes |
| Average tree nodes per flow (selected model) | 1,149 (3,000 flows) | 1,164 (1,000 flows, different sample) |
| C vs scikit-learn, max score difference | ≤ 7e-6 (Test D); 5e-7 (runbook) | 6.6e-6 |
| Alert agreement C vs scikit-learn | 100% | 100% |
| ESP32 RAM for inference | about 0.4 KB | 404 bytes |
| Simulated ESP32 time per flow, selected model | 0.29 to 0.72 ms (Test D estimate); 0.50 ms (runbook, mid) | 0.50 ms (dashboard table) |
| Dashboard confusion matrix at threshold 0.661 | TN 10,287 / FP 103 / FN 780 / TP 15,312 (Test B and doc) | same totals, now read from `results/dashboard/` (26,482 rows, sealed reserve not used; 10 build checks passed) |
| Models | V13 | byte-identical |

Times per flow depend on the machine (server Xeon, cloud VM, Windows laptop); never compare across them without saying so.

## 7. The assessment (7.5 / 10): what it did and did not see

It was a static inspection of the three notebooks and the V13 zip. Remarks such as "no README", "no automated tests", "V15 has no stored outputs" and "no hardware benchmark" describe the project **before** Phase 2:

| Assessment remark | Now |
|---|---|
| V15 SHAP notebook has no outputs | replaced by Test B (SHAP, noise, evasion, five seeds); results exist, but not in the repo |
| No lockfile / requirements | `tooling/pinned_requirements.txt` in the bundle; `requirements.txt` now added for this repo |
| No root README | added |
| No deployable service or hardware benchmark | still true: no inference API; edge numbers are laptop, server and simulated Pi / ESP32 estimates |
| No external, time-separated or device-level validation | still true; the main scientific weakness |
| Noise sensitivity | explained: it comes from IAT alone (Test B); the no-IAT model is the post-hoc fix |

## 8. Corrections to things said earlier

- The first version of this file said the dashboard was **new** in the repo and that the repo's per-IP table was invented without disclosure. More exactly: the dashboard existed before (14 Dec), the simulation was disclosed in the team's documentation, and the repo's copy dropped the warnings.
- It said the laptop's first run was on 15 Dec. The runbook shows a Windows laptop run on or before 12 Dec; the 15 Dec runs are re-runs.
- It said "the three throttle checks fail". They fail their tolerance on Windows and the repo now reports them as warnings.
- It said the edge kit's author was unknown. The runbook points to another AI session working from the hand-over bundle. Inferred, not confirmed.
