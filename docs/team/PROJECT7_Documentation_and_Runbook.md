# CET433 Project 7 — IoT Anomaly Detection for SMEs Belal Part
## Documentation, team runbook, and demo-video guide (Phase 2)

Written 2026-12-12. Audience: teammates who want to **reproduce every step**, and the person who will **record the demo video**.
Every number in this file comes from the test outputs listed in section 5; where something is an estimate or an assumption it says so. Please keep those labels when you quote them: the team defends orally.

---

## 1. Where the project stands

| Phase 2 criterion (12 marks) | Marks | Status | Evidence |
|---|---|---|---|
| Final models and improvement | 4 | evidence complete | V13 (10 models, grouped CV, baseline vs HGB), Test D size variants |
| Evaluation, explainability, robustness | 3 | evidence complete | Test B (SHAP, noise, evasion), Test C (IAT ablation, unseen families, seeds) |
| Working prototype / demo | 2 | **OPEN**: the alert dashboard / notebook app is not built yet | see sections 7 and 8 |
| Report and business case | 1.5 | **OPEN** | needs sourced cost assumptions |
| Oral and individual contribution | 1.5 | **OPEN** | every member must understand their own part |

Tests A, A2, B, C, D all passed their self-checks (37 + 30 + 30 + 10 + 9 = **116 checks**). On top of that we built a **laptop edge simulator** (Step D on a laptop with limited cores, threads and RAM), described in section 4. **Team decision: the ESP32 is not flashed. The edge evidence is the simulated ESP32 profile plus the simulated Raspberry Pi profiles (3 Pi classes), all produced by the laptop simulator.**

**Open team decisions** (nobody has decided yet): which model is "final" (recommended: HGB with all 46 features as the protocol result, plus HGB without IAT as the robustness improvement); which attack family is the headline "unseen attack" (recommended: Recon, mention Spoofing); where we present (online/offline); the deadline/defense date; who presents which part.

---

## 2. The project in one page

- **Task:** detect attacks in IoT network flows (course project 7, customer = SME managed-IT provider).
- **Data:** CIC-IoT-2023, Hugging Face mirror `lacg030175/CIC-IoT-2023-neto-full`, config `random_3way`, pinned revision `bc3fc53b0537cf558f404cf379434b925d14233a`. 46 numeric flow features. Families: Benign, BruteForce, DDoS, DoS, Recon, Spoofing, Web-based, and **Mirai (kept out of TRAIN/TEST on purpose, present only in VALIDATION)**.
- **Protocol (do not change):** models chosen by hash-grouped cross-validation on TRAIN only; alert thresholds calibrated on TEST only at **1% benign false-alarm rate**; VALIDATION is blind and only describes results. A 25% **sealed reserve** of VALIDATION (8,828 rows) exists and **must never be scored** until the final unseen-data demo decision.
- **Selected model:** HistGradientBoosting (HGB), learning rate 0.05, 63 leaves, 200 iterations, class-weight balanced, all 46 features. Baseline = Logistic Regression.
- **Frozen numbers (V13, recall at 1% FPR, primary validation):** HGB 0.905, LightGBM 0.911, Random Forest 0.918, Extra Trees 0.865, MLP 0.801, Logistic Regression 0.686, Isolation Forest 0.587, One-Class SVM 0.541, MLP autoencoder 0.444, Hybrid 0.905. Grouped-CV average precision: HGB 0.993 vs baseline 0.953. At 99% benign traffic HGB precision is about 0.48.
- **Environment rule:** the saved models are pickles from **scikit-learn 1.6.1 exactly**. Other versions break or silently differ.

---

## 3. Files every teammate needs

| File | What it is |
|---|---|
| `project7_v13_outputs_20261211_225344.zip` | the 10 fitted V13 models (`.joblib`), thresholds, metadata, audit CSVs |
| `P7_V16_cache.zip` | the four cached data samples (`train_pool`, `train_balanced`, `test_calibration`, `validation_primary`, Parquet). Also lives in Google Drive folder `p7_v16_cache` |
| `Handout_of_the_project_for_you_to_continue.zip` | the handoff bundle: `HANDOFF.md`, executed notebooks, all test results, tooling, brief text |
| `P7_edge_sim.zip` | the laptop edge simulator (section 4) |
| `P7_Tests_A_to_D_summary.xlsx`, `Project_7__Models__SHAP_and_IAT.xlsx` | one-page summaries for the report and the oral |
| `CET433_Project_Ideas_pages_1_2_9.pdf` | the course brief |

Everything uses free tools: Google Colab (free CPU), Python on a laptop, There is no GitHub repository (team choice).

---

## 4. What was done, step by step, and how to run each step

**The golden rule for every step:** open `test_manifest.json` in the output folder first. `"overall_pass": true` means all of that step's checks passed. A step is not "done" without this file.

### Step 0 — Phase 1 / V13 baseline (already done)
- **What:** leak-free pipeline (one `Pipeline` per model, split before fit, fixed seed, hash-grouped CV), 10 models, calibrated thresholds, validation by family, prevalence tables, robustness and LOFO (first versions).
- **Files:** notebooks `Project7_V13_Final.ipynb`, `Project7_V13_Evidence_EDA.ipynb`, `Project7_V15_SHAP_Robustness.ipynb` (this last one was never run; Test B replaces it). Output: `project7_v13_outputs_*.zip`.
- **Run:** not needed again. Use the zip as the frozen source of truth.

### Test A — Smoke test (Colab, ~6 min) → **PASS 37/37**
- **Gap closed:** nothing proved the saved models still worked in a fresh environment.
- **How:** Colab → File → Upload notebook → `notebooks_executed/P7_V16_A_smoke_test.ipynb` → Runtime → Run all → upload the V13 zip when asked. If it says "version mismatch": Runtime → Restart session, then run from the setup cell down.
- **Proves:** pinned dataset reachable, all 10 models load, real rows score correctly (HGB ROC-AUC 0.9998 on a fresh 8,000-row sample), SHAP runs, free Colab has 12.7 GB RAM / 2 CPUs.

### Test A2 — Data cache (Colab, ~47 min) → **PASS 30/30**
- **Gap closed:** the V13 zip contains no raw data, so no new experiment was possible.
- **How:** same as Test A with `P7_V16_A2_data_cache.ipynb`; it also asks for Google Drive access and saves to `MyDrive/p7_v16_cache`. This is the only slow step: it re-streams the dataset (TRAIN 8.6, TEST 5.2, VALIDATION 21.6 minutes). **Do not repeat it; copy the cache instead.**
- **Proves:** rebuilt samples equal V13's (row counts, per-label counts), all 10 models reproduce V13 recall/FPR with a difference of **0.0**.
- **Output:** `train_pool.parquet` (50,693 rows), `train_balanced.parquet` (50,693; same size as the pool because the attack quota cannot be filled, so "rebalancing" resamples nothing), `test_calibration.parquet` (33,643), `validation_primary.parquet` (26,482). The sealed reserve is saved separately and not scored.

### Test B — SHAP, noise robustness, evasion → **PASS 30/30** (about 1 minute)
- **How (Colab):** upload `P7_V16_B_shap_robustness_EXECUTED.ipynb` (or run the un-executed body), Run all; it opens the cache from Drive `p7_v16_cache`, or asks you to upload `P7_V16_cache.zip`, and asks for the V13 zip. Needs only the cache, not the raw dataset.
- **What it does:** TreeSHAP on the selected HGB (false positives and false negatives), 4 models × 4 noise severities × 5 seeds on the full 26,482 validation rows, and an evasion test (an attacker moves the top-k important features toward benign values).
- **Outputs:** `results/B_shap_robustness/` (SHAP CSVs and figures, `robustness_summary.csv`, `evasion_results.csv`, `noise_one_feature_at_a_time.csv`, `case_explanations.md` = plain-language story of each case).

### Test C — IAT ablation, unseen families, seeds → **PASS 10/10** (about 1 minute)
- **How:** same as Test B with `P7_V16_C_iat_lofo_seeds_EXECUTED.ipynb`.
- **What it does:** refits 5 models with and without the `IAT` feature; leave-one-family-out (hide each attack family, measure detection of the hidden family at 1% FPR); 5 random seeds for stability.
- **Outputs:** `results/C_iat_lofo_seeds/` (`c1_*` ablation, `c2_lofo_results.csv`, `c3_seed_*`, summary figure).

### Test D — Edge size and speed (server benchmark) → **PASS 9/9**
- **How:** `P7_V16_D_edge_benchmark_EXECUTED.ipynb` (same Colab recipe). Run on a server core limited to **one thread** (Intel Xeon 2.1 GHz). Not a Raspberry Pi.
- **What it does:** size, latency and throughput of the frozen models; smaller HGB/RF variants (size vs recall); exports the HGB to plain C and verifies it against sklearn; computes the ESP32 flash fit.
- **Outputs:** `results/D_edge/` (`d_size_speed_accuracy_table.csv`, figure, `c_export/*.c`, parity + ESP32-fit CSV, `d_pi_class_scaling_scenarios_ASSUMPTION.csv` = Pi times assumed as 3×/6×/10× slower).

### Step D on a laptop — the edge simulator (NEW, `P7_edge_sim.zip`)
Runs the edge test **on your own laptop while limiting cores, threads and RAM** to imitate small devices, and replays a stream of 500 flows/s through the model.

**Install once (Windows PowerShell; Mac/Linux use `python3` and `source p7env/bin/activate`):**
```
python -m venv p7env
.\p7env\Scripts\Activate.ps1          # in cmd.exe:  p7env\Scripts\activate
pip install numpy pandas psutil matplotlib ziglang
pip install scikit-learn==1.6.1 joblib threadpoolctl
```
`ziglang` supplies the C compiler on Windows (Mac: `xcode-select --install`; Linux: `build-essential`). The five frozen models are already inside `v13_models/`.

**Run (inside the unzipped `P7_edge_sim` folder):**
```
python edge_sim.py selftest                      # ~30 s: do the limiters and the C export work on THIS laptop?
python edge_sim.py all                           # self-test + all profiles (about 6-25 min depending on the laptop)
python edge_sim.py all --engines c               # only the C model, about 2 min
python edge_sim.py run --profile esp32_like --engines c   # the simulated ESP32
python edge_sim.py run --profile custom --cores 2 --threads 2 --ram-mb 256 --slowdown 4
python edge_sim.py profiles                      # list the built-in devices
```
Close heavy programs while it runs (timings get noisy). Results land in `edge_sim_out/`: `test_manifest.json`, `edge_sim_summary.md` (paste-ready tables), `edge_sim_results.csv`, `esp32_static_fit.csv`, `edge_sim_summary.png`, `raw/`.

**Profiles:**

| name | cores | threads | RAM cap | assumed slowdown | meaning |
|---|---|---|---|---|---|
| `laptop_full` | all | all | none | 1× | your laptop as it is |
| `laptop_1thread` | 1 | 1 | none | 1× | same conditions as the server Test D, for comparison |
| `pi4_like` | 4 | 4 | 2048 MB | 3× | Raspberry Pi 4 class |
| `pi3_like` | 4 | 4 | 1024 MB | 6× | Raspberry Pi 3 class |
| `pi_zero2_like` | 2 | 2 | 384 MB | 10× | Pi Zero 2 W (512 MB minus OS) |
| `esp32_like` | 1 | 1 | 16 MB process cap | cycle model | **simulated** ESP32-WROOM (240 MHz, 520 KB SRAM, ≈1.2 MB app flash), C model only |

**What is real and what is modelled — say this in the report:**
- **Real:** core pinning (Windows/Linux; not macOS), thread cap, RAM cap (a watchdog kills the process when it passes the cap and reports `OOM_KILLED_BY_RAM_CAP`), and agreement of the C model with scikit-learn.
- **Assumption:** the Pi slowdowns (3×/6×/10×).
- **Modelled:** C-model timings on Pi profiles = measured time here × slowdown, through a queue at the chosen arrival rate. **Simulated ESP32:** time per flow = visited tree nodes × 60 / 105 / 150 CPU cycles (low / mid / high) at 240 MHz, through the same queue; flash and RAM come from the compiled C object. This is a **simulation-based estimate, never measured on a board** (team decision).
- **Not included anywhere:** extracting the 46 features from packets.
- **Columns:** `emulated_device_ms_per_flow` = time per flow on the simulated device; `capacity_flows_s` = flows per second it could handle; `utilization_at_rate` = share of the CPU busy at 500 flows/s; **`keeps_up` = CPU busy < 95% of the time AND 99th-percentile latency < 1 s**. `OOM_KILLED_BY_RAM_CAP` is a legitimate finding ("does not fit").

**Results seen on the team's Windows laptop (8 logical CPUs, Python 3.13, gcc):**

| What | Result |
|---|---|
| C model, full 200×63, laptop | 9.6 µs per flow, same alerts as sklearn (max score diff 5e-7) |
| Simulated ESP32 (mid estimate), C model | full 200×63: 0.50 ms per flow (p99 latency 0.89 ms, about 25% busy at 500 flows/s); small no-IAT 0.12 ms; tiny 0.044 ms; all keep up |
| Python HGB, 1 thread | 1.67 ms per flow (server Test D: 1.9 ms) |
| Python HGB, all threads | 8.2 ms per flow, i.e. **more threads made single-flow scoring slower** |
| Python RAM | about 145–180 MB for every model, so all fit even the 384 MB Pi Zero profile |
| Random Forest / Isolation Forest, Python | 1.7–4 ms per flow: cannot sustain 500 flows/s on one core |
| 1-thread check vs Test D | ratios 0.55×–1.11×, i.e. the laptop run reproduces the server test |

**Known issues (read before recording or sending results):**
1. **CPU-speed throttle is unreliable on Windows.** The self-test checks `limiter_cpu_share_0.5/0.2/0.1` FAIL on Windows (achieved ≈97% or ≈0.4% instead of 50/20/10%), so `edge_sim.py all` ends with "3 CHECK(S) FAILED" and `overall_pass: false`. Consequence: for the **Python (sklearn) engine on Pi profiles, the p99 latency and `keeps_up` columns are not trustworthy**; the `emulated_device_ms_per_flow` column is still valid. The C rows and the simulated ESP32 do not use that throttle and are fine.
2. **ESP32 flash shows "0 KB" in the self-test lines on Windows** (a section-name parsing bug with the Windows compiler). The real values are ≈226 KB (full), 28 KB (small no-IAT), 7 KB (tiny), all far below the ≈1.2 MB app partition (RAM ≈0.2 KB static, far below the 300 KB budget); use `example_results/esp32_static_fit.csv` or its "formula" column. It works on Linux (tested).
3. macOS cannot pin cores (the program warns and continues).
4. Only the Linux code path was tested before sending; Windows/macOS were tested only through the output the team returned.

---

## 5. Key results (verify in `results/` before quoting)

1. **IAT is a probable dataset artifact the model leans on.** In HGB, IAT carries 57% of mean |SHAP|; the top 5 features carry 83%. IAT values cluster at <1 s, ≈8.3×10⁷ and ≈1.67×10⁸ (almost exactly twice the middle cluster), which real inter-arrival times would not do. Say "appears to be a capture/window artifact" (hypothesis, not proven).
2. **Noise brittleness comes entirely from IAT.** 5% multiplicative noise on IAT alone: benign FPR 1% → 50% (HGB), 48% (RF). Noise on any other single feature: ≤1.1%. Full-feature 5% noise: HGB 50.7%, RF 47.4%, LR 2.6%, IF 1.4%. 5% NaN corruption: HGB 6.6%, RF 3.5%.
3. **Without IAT** (thresholds recalibrated on TEST at 1%): HGB recall 0.905 → 0.822; RF 0.918 → 0.804; LR, IF, AE about unchanged. Under 5% noise FPR: HGB 50.7% → **3.8%**, RF 47.4% → **1.5%**. Lower recall, much more robust. **The no-IAT model is a post-hoc variant** (decided after seeing validation); by protocol the selected model is still HGB with all 46 features.
4. **Evasion** (upper bound, unconstrained attacker): HGB macro recall 0.905 → 0.482 when the top 5 features are moved, 0.148 for the top 10; RF 0.918 → 0.772 / 0.520; IF 0.587 → 0.467.
5. **Unseen families** (held-out family detection at 1% FPR; HGB all-46 / no-IAT; seen-in-training rate in brackets): BruteForce 0.25 / 0.36 (0.78 / 0.51); DDoS 1.00 / 0.99; DoS 1.00 / 1.00; Recon 0.64 / 0.52 (0.83 / 0.66); Spoofing 0.58 / 0.15 (0.79 / 0.57); Web-based 0.76 / 0.47 (0.73 / 0.54). DDoS/DoS look "found" only because the sibling flood family stays in training, so they are not evidence of zero-day ability. BruteForce (122 rows) and Web-based (252 rows) are too small for strong claims. Mirai (never in TRAIN/TEST) is caught ≈100% but resembles DDoS.
6. **Supervised vs unsupervised:** supervised recall 0.905 vs 0.587 (Isolation Forest) and 0.444 (autoencoder) at 1% FPR, but the unsupervised detectors do not depend on IAT and are far less brittle under noise. The autoencoder is unstable across seeds (std 0.05–0.11): do not rely on it.
7. **Confusion matrix (HGB, primary validation):** TN 10,287 / FP 103 / FN 780 / TP 15,312. Missed attacks are mostly Recon (405) and Spoofing (281), then Web-based (67), BruteForce (27).
8. **Edge (server, one thread, not a Pi):** frozen HGB 1.49 MB uncompressed / **0.62 MB compressed**, 1.6 ms per single flow, ≈56,000 flows/s in batches of 1,000. RF 16 MB / 3.5 ms; IF 6 MB / 4.2 ms; LR 4 KB; autoencoder 0.09 MB. A **model 6× smaller keeps ≈98% of the recall** (25 trees × 15 leaves = 0.096 MB, recall 0.866; 50×31 = 0.23 MB, 0.888; 100×31 = 0.41 MB, 0.898; full 200×63 = 1.49 MB, 0.905). The assumed required load of 500 flows/s is an assumption, not a measurement.
9. **C export** of the full HGB: 25,000 nodes, 9 bytes per node, ≈220 KB flash (fits an ESP32 with large margin), same alerts as sklearn on 3,000 validation flows (also with 5% missing cells). Average nodes per flow: 1,149 (full), 278, 101.
10. **Earlier "FPR = 0.000" worry resolved:** V13's robustness test used 250 benign rows (2.5 expected alerts at 1%); on all 10,390 benign rows the FPR is 0.99%. **Do not quote V13's one-seed robustness numbers; use Test B's five-seed full-validation numbers.**

---

## 6. Limitations to state in the report (honest list)
- Split is row-random; no device or session ID exists in the data, so "per-device models" (a brief item) need a justified deviation or device-type proxies.
- IAT looks like a capture artifact; the no-IAT model is post-hoc.
- Edge timings: server core / laptop, not a Raspberry Pi; Pi slowdowns are assumptions; ESP32 times come from a cycle-model simulation, not a board; packet-to-feature extraction is not timed.
- BruteForce and Web-based samples are small; the autoencoder is seed-unstable.
- Public data only, no live capture. Ethics: false-alert burden on analysts.

---

## 7. Remaining work and suggested owners (fill in names)

| Item | What it involves | Owner |
|---|---|---|
| **Demo + alert dashboard (2 marks)** | one Colab notebook app: upload a CSV of flows or use a built-in sample → frozen model + threshold → alert counts, alerts by attack type, top alerts, threshold slider showing false alerts per 100k, SHAP for a chosen alert, cost box. Free alternatives: Streamlit on a laptop, Hugging Face Spaces. Needs a decision on what counts as "unseen" (the sealed reserve is the cleanest, usable once) | ____ |
| Business case | turn `prevalence_evaluation_with_bootstrap_ci.csv` into missed-attack cost vs analyst minutes per false alert at 99% / 99.9% benign; costs must be stated and sourced (V13's FP=1, FN=10 are illustrative) | ____ |
| Report (10–15 pages) | problem, data/pipeline, models, evaluation, SHAP, robustness, IAT finding, unseen families, edge test, business case, limitations, ethics | ____ |
| Oral prep | each member rehearses their own part and the weak points above | everyone |

---

## 8. Instructions for the person making the demo video

**Important:** the rubric asks the demo to run "end to end on unseen data". The alert dashboard (section 7) does **not exist yet**. Record the video only after it is built, or record in two parts: Part 1 below (what exists today) and Part 2 (dashboard) later. Do not show a mock-up as if it were working.

### 8.1 Before you record (30-minute checklist)
- [ ] Unzip `P7_edge_sim.zip`, follow the install block in section 4, run `python edge_sim.py selftest` once. **On Windows it currently ends with 3 failed throttle checks (known issue 1)**. Either get the fixed version from whoever maintains the package, or avoid recording the self-test and use the commands in 8.3, which do not show those lines.
- [ ] Pre-run `python edge_sim.py all --engines c` and keep the finished `edge_sim_out/` folder open as a fallback; the live run takes about 2 minutes, so you can show it start and cut to the finished result.
- [ ] Have open in tabs: `P7_Tests_A_to_D_summary.xlsx`, `results/B_shap_robustness/` figures, `results/C_iat_lofo_seeds/c_ablation_noise_lofo.png`, `results/D_edge/d_size_speed_accuracy.png`, `edge_sim_out/edge_sim_summary.md`.
- [ ] Close notifications, chat apps and anything with personal data; set the screen to 1080p and zoom the terminal font to be readable.
- [ ] Do **not** open or score `validation_sealed_DO_NOT_SCORE.parquet` on camera.

### 8.2 Suggested outline (about 7–8 minutes; one speaker or split by owner)
| # | Segment | Show on screen | Say (key message) |
|---|---|---|---|
| 1 | Problem (30 s) | one slide | IoT devices in small businesses; the customer is an SME managed-IT provider; we detect attacks in network flows |
| 2 | Data and rules (45 s) | slide with the data/protocol bullets of section 2 | public CIC-IoT-2023; split before fit; thresholds calibrated on TEST at 1% false alarms; validation is blind; Mirai held out |
| 3 | Models (45 s) | `Project_7__Models__SHAP_and_IAT.xlsx` Models sheet | 10 models compared by grouped CV; HGB selected (AP 0.993 vs baseline 0.953); supervised beats anomaly detectors |
| 4 | Evidence (2 min) | Tests table (xlsx) + SHAP waterfall + noise figure | 116 automated checks passed; IAT carries 57% of attribution and looks like a capture artifact; 5% noise on IAT alone raises false alarms from 1% to 50%; removing IAT costs recall (0.905 → 0.822) but fixes robustness; unseen families Recon 64% vs 83% seen |
| 5 | Edge (2 min) | terminal running the commands in 8.3, then `edge_sim_summary.md` | model is 0.62 MB compressed; exported to C, same alerts as Python; laptop test under core/thread/RAM limits imitating three Raspberry Pi classes and a simulated ESP32 (≈226 KB flash of ≈1.2 MB; ≈0.5 ms per flow estimated) |
| 6 | **Dashboard demo (1–2 min, after it exists)** | the app | upload unseen flows → alerts → click an alert → SHAP explanation → threshold slider → cost box |
| 7 | Limitations (30 s) | slide with section 6 | say them out loud: IAT artifact, post-hoc no-IAT model, estimates for the Pi, small families |

### 8.3 Commands to run live in segment 5 (inside the `P7_edge_sim` folder, environment activated)
```
python edge_sim.py profiles
python edge_sim.py run --profile esp32_like --engines c
python edge_sim.py run --profile pi4_like --engines c
python edge_sim.py run --profile pi_zero2_like --engines c
```
Then open `edge_sim_out/edge_sim_summary.md` (tables) and `edge_sim_summary.png`. Point out: **RAM cap enforced**, **cores pinned**, **the C model gives the same alerts as sklearn (`alert_agreement` ≈ 1.0)**, and the column `keeps_up`.
For the full comparison of Python vs C, use the pre-run `edge_sim_out/` from `python edge_sim.py all` and say that on this laptop one thread beats many threads for single-flow scoring (HGB 1.67 ms vs 8.2 ms). If you quote Python Pi-profile latencies from a Windows run, add "the speed throttle is not reliable on Windows" or use only the `emulated_device_ms_per_flow` column.

### 8.4 Wording to use and to avoid
| Say | Do **not** say |
|---|---|
| "simulated ESP32, estimated from a cycle model" | "the ESP32 runs it in 0.5 ms" or "we measured on an ESP32" |
| "assumed 3×/6×/10× slower than this laptop" | "measured on a Raspberry Pi" |
| "appears to be a capture artifact" | "IAT is a bug / is fake" |
| "detects 64% of Recon when it was never seen in training" | "detects unseen attacks" in general, or DDoS/DoS as proof of zero-day |
| "HGB with 46 features is the protocol result; the no-IAT model is a post-hoc robustness improvement" | "we chose no-IAT by cross-validation" |
| "at 99% benign traffic precision is about 0.48" | "the model is 99.9% accurate" |
| "feature extraction from packets is not included in our timings" | "end-to-end on the device" |

### 8.5 Recording tips
- One continuous take per segment; use any free screen recorder (OBS Studio, or the Windows Game Bar `Win+G`). Export MP4, 1080p.
- If a command takes more than 20 seconds, say "this takes about two minutes, here is the finished output" and cut to the pre-run folder.
- Read numbers from the screen exactly as shown; round only as in this document.
- Keep a short script per segment and rehearse once; every member must be able to answer questions about their own segment (oral marks).
- Re-check against section 5 before publishing: if a number in the video disagrees with section 5, section 5 wins.

---

## 9. Pitfalls already hit (do not repeat)
- Colab preloads `datasets` 5.x; the notebooks' install cell restarts the session when versions differ. Keep `datasets==4.8.5`, `scikit-learn==1.6.1`.
- Anything that needs the raw dataset must run in Colab (the assistant's sandbox cannot reach huggingface.co); anything using the cache can run anywhere.
- Do not tune thresholds or choose models on VALIDATION; that is why the no-IAT model is called post-hoc.
- Never score the sealed reserve before the final decision.
- Two concurrent runs once overwrote the same checkpoint files: run one notebook at a time per output folder.

## 10. Advanced: re-running B, C, D without Colab
Developer route used by the assistant: Python 3.13 virtual environment with `tooling/pinned_requirements.txt`; set `P7_LOCAL_TEST=1`, `P7_V13_ZIP=<path to V13 zip>`, `P7_OUT=<output folder>`, `P7_CACHE=<folder with the four parquet files>`, `MPLBACKEND=Agg`; build with `tooling/build_nb.py testB_body.py out.ipynb` and execute with `tooling/run_nb.py in.ipynb out.ipynb`. Colab is simpler for teammates; use this only if Colab is unavailable.

## 11. Map of the handoff bundle
```
HANDOFF.md                         full technical handoff (for an AI assistant or a careful human)
notebooks_executed/                A, A2 (Colab originals), B, C, D (executed, with outputs)
results/A_smoke, A2_cache          manifests, reproduction table
results/B_shap_robustness/         SHAP CSVs + figures, robustness, evasion, case_explanations.md
results/C_iat_lofo_seeds/          ablation, LOFO, seeds, figure
results/D_edge/                    size/speed table, figure, c_export/*.c, parity + ESP32-fit, Pi scaling (ASSUMPTION)
tooling/                           shared code, notebook builders, pinned_requirements.txt
reference/                         course brief text, V13 auto report + metadata, earlier plan
P7_edge_sim/ (separate zip)        laptop simulator (incl. simulated ESP32), example_results/ (the ESP32 sketches in this zip are unused)
```
