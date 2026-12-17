# CET433 Project 7: IoT and Smart-Device Anomaly Detection for SMEs

Phase 2 project repository. This file explains **what the project is, what happened, what is (and is not) in this repo, and how to run it.**

- Order of events: [TIMELINE.md](TIMELINE.md)
- What changed between the earlier work, the edge kit and this repo: [DIFFERENCES.md](DIFFERENCES.md)
- Detailed guide to the edge simulator and the ESP32 sketches: [docs/EDGE_SIM_GUIDE.md](docs/EDGE_SIM_GUIDE.md)

---

## 1. The project in five lines

- **Goal:** detect attacks on IoT traffic cheaply enough that a small business (SME) could actually run it, including on small devices.
- **Data:** CIC-IoT-2023, Hugging Face mirror `lacg030175/CIC-IoT-2023-neto-full`, config `random_3way`, pinned revision `bc3fc53b0537cf558f404cf379434b925d14233a`. Each row is one network flow described by 46 numeric features.
- **Protocol (called V13, do not change it):** models are chosen with hash-grouped cross-validation on TRAIN only. The alert threshold is set on TEST so that at most 1% of benign flows are flagged. VALIDATION is blind and only described, never tuned on. A 25% **sealed reserve** of VALIDATION (8,828 rows) must never be scored. Mirai is absent from TRAIN/TEST and only appears in VALIDATION, so it works as an "unseen attack" example.
- **Final model family:** HistGradientBoosting (HGB), plus Random Forest, Logistic Regression, Isolation Forest and a small MLP autoencoder for comparison. Frozen V13 results on the primary validation set: HGB attack recall 0.905 at benign FPR about 1%; Random Forest 0.918.
- **This repo covers the edge part only:** can the chosen model run on a small device, and a local dashboard that shows the results. It does **not** contain the training code, the dataset, or the other tests (see section 3).

## 2. What happened (short version)

1. V13 produced the frozen models and thresholds (11 Dec 2026).
2. Step 1 and 2 of the Phase 2 plan were run as five notebooks (A, A2, B, C, D) on 12 Dec 2026. All passed their checks: 116 checks in total. Findings that matter:
   - The `IAT` (inter-arrival time) feature carries about 57% of the model's attention. Adding 5% noise to that one feature pushes the benign false-alarm rate from 1% to about 50% for HGB and Random Forest. A no-IAT variant (made after the fact, so it is not part of the V13 protocol) cuts that to about 4%, at the cost of recall (0.905 to 0.822).
   - On families the model never saw in training, detection varies a lot: Recon 0.64, Spoofing 0.58, BruteForce 0.25, Web-based 0.76; DDoS and DoS are about 1.00.
   - The selected HGB exports to C code of about 225 KB flash and about 0.4 KB RAM, and its decisions match scikit-learn on all tested flows.
3. On 12 Dec 2026 an edge kit (`edge/edge_sim.py`, C export, three ESP32 sketches) arrived and the team wrote a runbook. **Team decision: the ESP32 is not flashed**; the edge evidence is a *simulated* ESP32 plus simulated Raspberry Pi profiles, all run on a laptop.
4. On 13 to 14 Dec an alert dashboard was built in four versions (a static page with precomputed results), with a separate notebook that makes a **simulated** per-IP view. A teammate then wrapped the page in a local server, a pipeline runner and a `.bat` launcher.
5. Everything in this repo was committed in one commit on 15 Dec 2026, so Git history shows none of this. See [TIMELINE.md](TIMELINE.md) for the order and [DIFFERENCES.md](DIFFERENCES.md) for what is and is not here.

## 3. What is in this repo

Everything the project has, grouped by kind. **Every folder has a `SUMMARY.md`** that explains each file in it: how it works, what it outputs and where. Start with [SUMMARY.md](SUMMARY.md).

| Folder | What is in it |
|---|---|
| `docs/` | Team runbook, dashboard addendum, assessment, hand-over, course brief, two spreadsheets, the edge guide, the reorganisation map |
| `data/` | `cache/` (4 parquet samples) and `edge_testset/` (3,000-flow stream). The raw dataset is streamed from Hugging Face and the sealed reserve is kept outside the repo |
| `models/v13/` | The 10 frozen V13 models, thresholds, run metadata |
| `notebooks/` | `v13/` (Phase 1) and `tests/` (Tests A to D) |
| `tooling/` | Builders and runners for the test notebooks (developer use) |
| `edge/` | Edge simulator, C export of the model, ESP32 sketches |
| `dashboard/` | Local server, pipeline runner and the dashboard page |
| `results/` | `v13/` tables and report, `tests/` A to D outputs, `edge/` simulator runs |

**Not in the repo:** the written report, business case and oral preparation (not started); the notebook `CIC_IoT_2023_alerts_per_ip.ipynb` (its outputs are in `results/per_ip/`) (not supplied; the team says the dashboard in this repo is the current version, so no separate 14 Dec file is needed); the sealed reserve; the raw dataset.

The repo was reorganised on 16 Dec 2026 from a flat layout. See [docs/REORGANIZATION_MAP.md](docs/REORGANIZATION_MAP.md) for where each old file went.

## 4. Set up (once)

You need **Python 3.10 to 3.13**, and a C compiler only on Linux/macOS (Windows uses `ziglang` from pip).

**Why a virtual environment:** the frozen models load only with `scikit-learn==1.6.1`. A venv keeps that version away from your other projects. The `.bat` file also looks for `.p7env\`, and `.p7env` is in `.gitignore`, so every teammate creates their own.

**Windows (PowerShell, inside the repo folder)**
```
python -m venv .p7env
.\.p7env\Scripts\python.exe -m pip install --upgrade pip
.\.p7env\Scripts\python.exe -m pip install -r requirements.txt
```

**Linux / macOS**
```
python3 -m venv .p7env
source .p7env/bin/activate
pip install -r requirements.txt
```
Linux also needs `sudo apt install build-essential`; macOS needs `xcode-select --install`. macOS cannot pin CPU cores, so that check is skipped there.

If scikit-learn is not exactly 1.6.1, the Python-model part is skipped with a warning and only the C model runs.

## 5. How to run

Run every command **from the project root** with the venv's Python (`.p7env\Scripts\python.exe` on Windows, `.p7env/bin/python` elsewhere).

### 5.0 Build the dashboard data (once)
The page reads its numbers from CSV files, so make them first (about 15 s, venv with scikit-learn 1.6.1):
```
python dashboard/build_dashboard_data.py
```
It writes `results/dashboard/` and prints 11 checks (all must be PASS). If it stops with "pyarrow is missing", run `python -m pip install -r requirements.txt` (pyarrow is in the file now; it was missing from the first version). The files are already in this repo, so you only need this if you change the model or sample. **The page must be opened through the server** (below), not by double-clicking the HTML file.

### 5.1 Dashboard (Windows, easiest)
Double-click `Start P7 Dashboard.bat`. It starts the local server at http://127.0.0.1:8080/, opens the browser, and runs the **quick** check (C model only, 1,000 flows, about a minute). The status strip on the page refreshes every 15 seconds.

For the full evaluation (about 10 to 25 minutes):
```
.\.p7env\Scripts\python.exe dashboard\dashboard_pipeline.py full
```

### 5.2 Dashboard without the .bat file (any system)
```
python dashboard/dashboard_pipeline.py quick        # starts the server by itself and opens the browser
python dashboard/dashboard_pipeline.py full --no-browser
python dashboard/dashboard_server.py                # server only, then open http://127.0.0.1:8080/
```

### 5.3 Edge simulator directly
```
python edge/edge_sim.py selftest                  # about 20 s: do the limiters work, does the C code match sklearn
python edge/edge_sim.py all                       # self-test + all profiles, about 10 to 25 min
python edge/edge_sim.py all --engines c           # C model only, about 2 min
python edge/edge_sim.py run --profile esp32_like --engines c
python edge/edge_sim.py run --profile custom --cores 2 --threads 2 --ram-mb 256 --slowdown 4
python edge/edge_sim.py profiles                  # list the device profiles
```
`--rate 500` is the **assumed** incoming load (flows per second); change it to test other loads. Results go to `results/edge/latest/` (overwritten each run; copy what you want to keep).

### 5.4 ESP32 (optional; the team decided on 12 Dec not to flash it)
The edge evidence in the report is the *simulated* ESP32 (`--profile esp32_like`), an estimate from a cycle model. If the team changes its mind, open `edge/esp32/ids_small_50x31_noIAT/ids_small_50x31_noIAT.ino` in Arduino IDE 2.x (board: ESP32 Dev Module, 115200 baud), upload, close the Serial Monitor, then:
```
python edge/esp32/esp32_collect.py --port COM5 --label "ESP32-WROOM, USB powered"
```
Full steps and fixes for upload problems: `edge/esp32/SUMMARY.md` and `docs/EDGE_SIM_GUIDE.md`, section 6. The sketches have only been compiled on a PC with a stand-in for the Arduino functions, **not** with the real ESP32 toolchain.

### 5.5 Tests A to D (Colab)
Open `notebooks/tests/`, upload a notebook to Colab, Runtime, Run all. Needs the V13 zip (zip `models/v13/` with the V13 tables) and, for B, C and D, the cache (`data/cache/`, or the Drive folder `p7_v16_cache`). Details and the offline route: `notebooks/tests/SUMMARY.md` and `tooling/SUMMARY.md`. Results are already in `results/tests/`, so re-running is only needed if something changes.

### 5.6 How to know a run worked
Open the run's `test_manifest.json` first and look for `"overall_pass": true`. For the edge simulator that is `results/edge/latest/test_manifest.json`.

### 5.7 What was checked after the reorganisation
On Linux with scikit-learn 1.6.1: `edge/edge_sim.py selftest` passed all required checks, `dashboard/dashboard_pipeline.py quick` passed (7 checks), the dashboard server returned the page and the status JSON, and regenerating the ESP32 sketches gave identical files. **Not tested:** Windows, the `.bat` file, the Colab notebooks (unchanged), a real ESP32.

## 6. What the numbers in the repo mean

Use these words in the report, and no stronger.

| Item | Status |
|---|---|
| Model sizes, flash/RAM of the C export, C-versus-sklearn agreement | **Measured** (C export ≤ 7e-6 score difference, 100% same alerts on 3,000 flows, also with 5% missing cells) |
| Time per flow on the laptop (C: about 0.001 to 0.02 ms; sklearn per-flow: about 1.5 ms single thread) | **Measured** on that laptop, with feature extraction from packets **not included** |
| Raspberry Pi results (3x, 6x, 10x slower) | **Assumption.** No Pi was available; the factors are modelled |
| ESP32 time per flow | **Estimate** (visited tree nodes × 60 to 150 CPU cycles at 240 MHz) until the board is run |
| "keeps up" | True when the device is busy less than 95% of the time **and** 99th-percentile latency is under 1 s at the assumed rate (500 flows/s). The rate is an assumption |

## 7. Known problems and limits (be upfront about these)

1. **Windows CPU throttle does not work reliably.** In `results/edge/windows_selftest_15dec/test_manifest.json` the requested CPU shares 0.5/0.2/0.1 were achieved as 0.015/0.861/0.917. Before the repo this made `edge_sim.py all` end with `overall_pass: false` on Windows (runbook, known issue 1); the repo now marks these three checks as warnings, which hides the failure from the pass/fail verdict but does not fix the throttle. The Python/sklearn "Pi-like" rows are therefore not trustworthy (only `emulated_device_ms_per_flow` is valid); the C rows (measured time × assumed slowdown) are unaffected.
2. **The dashboard's per-IP table is simulated.** The dataset's 46 features contain no IP addresses. The IPs (`192.168.1.x`, `203.0.113.x`, `198.51.100.x`) and roles were generated, the counts are double-counted (each alert shows at its source and destination), and the detector is a separate benign-baseline envelope (K = 6 features outside the 1-99% range, IAT excluded), not the HGB. The page now says all of this above the table, built from `results/per_ip/run_manifest.json` (12 Dec run, 10/10 checks passed; real stream: 43,379 alerts, 8 false). Say "demo dataset", never "alerts in our network".
3. **The threshold panels are computed offline, once.** They are not scored in the browser: `dashboard/build_dashboard_data.py` scores the 26,482-row primary validation set (sealed reserve excluded) and writes `results/dashboard/*.csv`; the page only reads CSVs. Re-run the build if the model or sample changes. The threshold slider is for explanation: never choose a threshold with it.
4. **Three recall numbers exist; always say which.** HGB 0.905 (macro over fine labels, the V13 headline); 87.7% (average of seven families at the selected threshold, shown on the dashboard card); 95.2% (flow-weighted, 15,312 of 16,092 attack flows).
5. **`dashboard_server.py` also forgives failed CPU-share checks on Windows.** This overlaps with the change in `edge/edge_sim.py`; keep one of the two.
6. **The per-IP stream may overlap the sealed reserve (not measured).** The per-IP notebook streamed 50,000 validation rows; the sealed reserve is a 25% sample of the same partition. An estimate from the V13 scan counts says roughly 650 to 750 sealed rows (about 1.5%) may be in the stream, about 90 of them in the benign rows that set the per-IP detector's baseline. The V13 models never scored them, so the V13 numbers stand, but the reserve is then not untouched by that detector. Measure it with `tooling/check_per_ip_sealed_overlap.py` (needs the real sealed file from your Colab run) and say which it is if asked.
7. **The no-IAT model is a post-hoc variant.** Present V13 HGB as the protocol result and no-IAT as a robustness improvement, never as the original selection.
8. **IAT dependence is a real weakness.** 5% noise on one feature pushes the benign false-alarm rate to about 50%. IAT clusters at about 8.3e7 and 1.67e8, which looks like a capture artefact (a hypothesis, not proven).
9. **The unseen-attack evidence is thin.** BruteForce (122 rows) and Web-based (252 rows) are too small to headline; use Recon, with Spoofing second. DDoS and DoS look "found" only because a sibling flood family stays in training.
10. **No ESP32 or Raspberry Pi was measured.** Pi times use assumed 3x/6x/10x slowdowns; ESP32 times come from a cycle model. Say "simulated" and "estimated". The sketches have never been compiled with the real ESP32 toolchain.
11. **Training code is not in the repo.** The pipeline can only re-evaluate the frozen models.
12. **Not a deployable product.** There is no inference API, no external or time-separated validation, and packet-to-feature extraction is not timed (see `PROJECT_ASSESSMENT.md`).

## 8. Still to do

- Done 16 to 17 Dec: dashboard warnings restored, figures and a limits box added. Left: read the page once against the runbook wording before recording.
- Demo (2 marks): the dashboard does not yet take uploaded flows, show SHAP for a chosen alert, or have a cost box. Decide what counts as "unseen data" (the sealed reserve is the cleanest, usable once).
- Business case: needs sourced cost assumptions (V13's FP=1, FN=10 are illustrative).
- Written report (10 to 15 pages) and oral preparation; every member must understand their own part.
- Decide the headline unseen family (recommended: Recon) and the final-model story (V13 HGB as the protocol result; no-IAT as the post-hoc robustness improvement).
- Confirm the deadline or defence date and who presents what.
- Add the Test A to D notebooks and results, the runbook and the dashboard addendum to the repo (or link them).
- Optional: flash the ESP32 and replace the cycles-per-node estimate (the team decided on 12 Dec not to).

## 9. Team and AI-use disclosure

Fill in before submission. The brief's AI-use policy applies, so state this honestly.

| Part | Done by | Checked by |
|---|---|---|
| V13 training and notebooks | TODO | TODO |
| Tests A to D (smoke, cache, SHAP/robustness, IAT/unseen/seeds, edge) | Claude (AI assistant), run and reviewed by TODO | TODO |
| `edge/edge_sim.py`, C export, ESP32 sketches, runbook | Most likely another AI session working from the hand-over bundle (inferred from the runbook; **confirm**) | TODO |
| Dashboard page, per-IP notebook, dashboard addendum | An AI assistant (the addendum says its build scripts ran in its own sandbox and are not in the team zip); requested and reviewed by TODO | TODO |
| Local server, pipeline runner, `.bat`, repo set-up | TODO (a teammate) | TODO |
| Report, business case, oral | TODO | TODO |

## 10. Folder map

```
README.md  SUMMARY.md  TIMELINE.md  DIFFERENCES.md  requirements.txt  .gitignore
Start P7 Dashboard.bat
docs/        team/ handoff/ brief/ spreadsheets/  EDGE_SIM_GUIDE.md  REORGANIZATION_MAP.md
data/        cache/ (4 parquet)   edge_testset/ (3,000 flows)
models/v13/  10 .joblib + thresholds + metadata
notebooks/   v13/ (3)   tests/ (A, A2, B, C, D)
tooling/     builders and runners for the test notebooks
edge/        edge_sim.py  sk_compat.py  c_export/  esp32/  tools/
dashboard/   dashboard_server.py  dashboard_pipeline.py  P7 IoT Alert Dashboard.html
results/     v13/   tests/ (A_smoke A2_cache B_shap_robustness C_iat_lofo_seeds D_edge)   edge/ (latest, cloud_vm_full_run_12dec, windows_selftest_15dec)
```
