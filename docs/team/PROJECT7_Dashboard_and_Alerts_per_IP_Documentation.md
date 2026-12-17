# CET433 Project 7 — IoT Anomaly Detection for SMEs
## Documentation addendum: the alert dashboard (final form) and the alerts-per-IP notebook (Phase 2)

Written 2026-12-14. Audience: teammates who want to **reproduce or extend the dashboard**, the person who will **record the demo video**, and anyone who has to **defend the per-IP panel orally**.
This file extends `PROJECT7_Documentation_and_Runbook.md` (section numbers below refer to that runbook where stated). Every number in this file comes from the files listed in section 6 or from a check described here; where something is an estimate, an assumption or a simulation it says so. Please keep those labels when you quote it: the team defends orally.

---

## 1. Where this fits

| Phase 2 criterion | Marks | Status after this addendum | Evidence |
|---|---|---|---|
| Working prototype / demo | 2 | **partly closed**: the dashboard exists and runs in any browser. It does **not** yet take uploaded flows, show SHAP for a chosen alert, or have a cost box (see section 8) | `p7_alert_dashboard.html`, section 3 |
| Report and business case | 1.5 | still **OPEN**: the cost box was built and then removed (section 7); the cost assumptions are still unsourced | runbook section 7 |

The dashboard is **a static page with precomputed data**. Nothing is scored live in the browser: the frozen HGB model scored the validation sample once, and the results are embedded in the page.

---

## 2. The dashboard in one page

- **What it is:** one self-contained HTML file (about 40 KB, no libraries, no internet needed). Open it in any browser. It also exists as a hosted page: `https://claude.ai/artifact/CAKrxwgRxRwh9Svz8EkL37` (private to its owner until shared).
- **Model behind the main panels:** the frozen V13 **HistGradientBoosting** (HGB, 200 iterations, 63 leaves, all 46 features), scored on the **primary validation sample** (`validation_primary.parquet`, **26,482 flows**; 10,390 benign and 16,092 attack flows).
- **Threshold:** the frozen protocol threshold **0.6609733700752258** (`selected_thresholds.json`, key `HistGradientBoosting`; calibrated on TEST at 1% benign false-alarm rate). The page shows it as 0.661.
- **Reproduction check:** at that threshold the sample gives **TN 10,287 / FP 103 / FN 780 / TP 15,312** (15,415 alerts), identical to runbook section 5, item 7.
- **Per-IP panel:** comes from a **different detector on a different sample** (section 5). It is not HGB.
- **Not touched:** the sealed reserve (8,828 rows) was never scored.

---

## 3. What each panel shows

| Panel | What it shows | Data source | Reacts to the slider? |
|---|---|---|---|
| Alert threshold slider | 191 positions: 0.050 to 0.995 in steps of 0.005, plus the exact selected 0.661. Button "Reset to selected" | grid built in step 2 of section 4 | — |
| Four cards | total alerts; true alerts (real attacks); false alerts (benign flows flagged); macro attack recall | HGB scores, validation sample | yes |
| Alerts by attack type | bars for DDoS, DoS, Mirai, Recon, Spoofing, Web-based, BruteForce, and a red bar for benign flows wrongly alerted ("Benign (false)"); each bar shows alerts / all flows of that type | HGB scores | yes |
| False alerts vs threshold | line of false alerts in this sample against the threshold; dashed line = selected threshold, dot = current slider position | HGB scores | dot moves |
| Top alerts by score | top 10 alerts at or above the threshold: row number in `validation_primary.parquet` (0-based), score, offline label, true or false alert. Check box "false alerts only" | HGB scores; list holds the **120 highest-scoring flows plus the 50 highest-scoring benign flows** (170 rows after removing duplicates) | yes |
| Per-IP alerts | 119 IPs, four role cards, role filter, 10 columns with a one-line explanation under each | `alerts_per_ip.csv` (section 5) | **no** (fixed counts) |
| Edge deployment | per hardware profile: C full model ms/flow, p99 ms, C tiny model ms/flow, scikit-learn per-flow ms, keeps up | `edge_sim.py` text log | no |
| Model comparison | 10 models: macro recall, benign FPR, average precision, with an explanation under each column | `primary_validation_headline_metrics.csv` | no |
| Defense notes | six short bullets (IAT artifact, no-IAT trade-off, evasion, prevalence, limits, ethics) | runbook section 5 and 6 | no |

"Offline label" shows the ground truth. It is there for evaluation only; on live traffic that column would not exist.

---

## 4. How the dashboard was built, step by step

**The golden rule:** the numbers on the page must be reproducible from the frozen files. The check is the confusion matrix in step 1.

### Step 1 — Score the validation sample with the frozen HGB
- **Environment:** Python with **scikit-learn 1.6.1 exactly** (runbook section 2), `pyarrow`, `joblib`, `pandas`.
- **Inputs:** `validation_primary.parquet` (from `P7_V16_cache.zip`), `histgradientboosting.joblib`, `project_metadata.json` (`feature_columns`), `selected_thresholds.json` (both from the V13 zip).
- **Gotcha:** the pickle needs the helper `FiniteValueEncoder` and the function `signed_log1p` to exist in `__main__` before `joblib.load`. They are defined in `tooling/common.py` of the handoff bundle.
- **Core of the scoring (after the two helpers are defined):**
```
spec  = joblib.load('histgradientboosting.joblib')          # dict with key 'model'
score = spec['model'].predict_proba(v[feature_columns])[:, 1]
alert = score >= 0.6609733700752258
```
- **Check:** TN 10,287 / FP 103 / FN 780 / TP 15,312. If this does not match, stop.

### Step 2 — Precompute the threshold tables
For each of the 191 thresholds, count alerts in total and per attack family (benign alerts = false alerts). This is why the slider needs no model in the browser.

### Step 3 — Build the top-alerts list
The 120 highest-scoring flows plus the 50 highest-scoring benign flows, duplicates removed (170 rows). The page shows the first 10 that pass the current threshold. Scores near 1.0 are saturated, so many top alerts are near-ties.

### Step 4 — Edge numbers from the `edge_sim.py` log
- **Source:** the PowerShell log `p7env_PS_DSUTNetworkProjectMy_wor.txt` (a run of `python edge_sim.py all` on the team's laptop; see runbook section 4).
- **Kept:** the three C engines (full 200×63, small 50×31 no-IAT, tiny 25×15) and scikit-learn **HGB only**, per-flow and micro-batch, for the six profiles `esp32_like`, `pi_zero2_like`, `pi3_like`, `pi4_like`, `laptop_1thread`, `laptop_full`.
- **Dropped:** the other models' scikit-learn rows, peak-RAM columns, and the self-test lines (the self-test result is summarised as a caveat instead).
- **Flash and RAM figures on the page** (225,662 bytes flash, about 404 bytes RAM for inference, same alert decisions as scikit-learn on 3,000 rows) come from `results/D_edge/d_c_export_parity_and_esp32_fit.csv`, not from the log. The log's own self-test line shows a static RAM of 188 B and "0 KB" flash (runbook known issue 2); the 404 B is the inference figure from Test D.

### Step 5 — Model comparison
From `primary_validation_headline_metrics.csv`: columns `macro_attack_recall`, `unweighted_benign_fpr`, `macro_weighted_average_precision`, sorted by recall. The row the file calls `anomaly` is shown as "One-Class SVM (anomaly)" because its recall (0.541) matches the One-Class SVM in runbook section 2. **Please confirm this label.**

### Step 6 — Per-IP panel
Loaded from `alerts_per_ip.csv`, produced by the notebook in section 5. All 119 rows are embedded; the role filter and bars are computed in the browser.

### Step 7 — Publish
One self-contained HTML file. Fonts are the system fonts; colours follow the browser's light or dark mode.

**Reproducibility note:** the build scripts for steps 2 to 7 were run by the AI assistant in its own sandbox and are **not** in the team zip. The final HTML contains all data, so the page itself is the deliverable. If a number must change, repeat step 1 and ask for the page to be rebuilt, or send the build scripts to the team.

---

## 5. Where the alerts per IP come from

**Notebook:** `CIC_IoT_2023_alerts_per_ip.ipynb` (Colab, free CPU). It is **standalone**: it loads no `.joblib` file, no scikit-learn pipeline and no V13 class. Output: `alerts_per_ip.csv`.

### 5.1 How to run it
- Colab → File → Upload notebook → Runtime → Run all. It installs `datasets` and `pyarrow` and streams the data from Hugging Face. **About 4 minutes for 50,000 rows** (about 220 rows/s on free Colab).
- Writes a folder `p7_alerts_per_ip/` and downloads it as a zip: `alerts_per_ip.csv`, `mirrored_flows_with_ips.csv` (row-level stream), `top_ips_by_alerts.png`, `run_manifest.json` (10 pass/fail checks, `all_checks_passed`).
- Offline alternative: set `SOURCE = 'local'` and point `LOCAL_PATH` to `validation_primary.parquet`.

**Settings used (cell 1 of the notebook):**

| Setting | Value | Meaning |
|---|---|---|
| `HF_DATASET` / `HF_CONFIG` / `HF_SPLIT` | `lacg030175/CIC-IoT-2023-neto-full` / `random_3way` / `validation` | same mirror and config as V13; the validation split includes Mirai |
| `HF_REVISION` | `bc3fc53b0537cf558f404cf379434b925d14233a` | pinned, same as V13 |
| `MAX_ROWS`, `SHUFFLE_BUFFER` | 50,000, 100,000 | rows streamed; the shuffle is bounded, so it is **not a uniform sample** of the split |
| `SEED` | 42 | everything is deterministic |
| `EXCLUDE_FEATURES` | `IAT` | the likely capture artifact (runbook section 5, item 1) |
| `REF_BENIGN_FRACTION` | 0.30 | share of benign rows used as reference and **removed from the stream** |
| `TARGET_FPR` | 0.01 | benign false-alert target for the alert rule |
| `N_DEVICES`, `N_CLOUD`, `N_ATTACKERS`, `N_BOTS` | 105, 8, 6, 5 | simulated IP layout |

### 5.2 The detector (not HGB)
A **benign-baseline envelope**, about 30 lines of NumPy:
1. Half of the reference benign rows learn, for each feature, the 1st to 99th percentile range on a signed-log scale.
2. A flow's **score** is the number of features outside that range.
3. A flow is an **ALERT** when its score is at least **K**, the smallest value whose false-alert rate on the *other* half of the reference benign rows (the calibration slice) is at most 1%.
4. 45 of the 46 features are used (IAT excluded). Labels are used only to pick the benign reference rows and to score the result afterwards.

This is a different method, a different threshold rule and a different sample from the HGB in sections 2 to 4. **Do not compare the two sets of numbers.**

### 5.3 How the IPs are made (SIMULATED)
The CIC-IoT-2023 flow-feature files contain **no IP addresses** (IPs exist only in the raw PCAPs), and our four cached samples have none either (runbook section 6). The notebook looks for real IP columns; finding none, it creates a deterministic **simulated** layout and writes `ips_are_simulated: true`:

| Role | Count | Addresses | Rule |
|---|---|---|---|
| device | 100 | `192.168.1.x` | benign traffic source (some chattier, log-normal weights) and attack victims |
| device_mirai_bot | 5 | `192.168.1.x` (random among the 105) | source of every Mirai flow |
| cloud_server | 8 | `198.51.100.x` | destination of benign flows |
| attacker | 6 | `203.0.113.x` | source of attack flows; one fixed attacker per attack label (CRC32 of the label modulo 6) |

Benign flow: device → cloud server. Attack flow: attacker → victim device, with victims drawn from a skewed (Zipf-like) distribution so a few devices are hit much more often. The detector never sees the IPs. The address ranges are the reserved documentation ranges.

### 5.4 The columns of `alerts_per_ip.csv`

| Column | Meaning |
|---|---|
| `ip`, `role` | simulated address and its role |
| `alerts_total`, `alerts_as_src`, `alerts_as_dst` | alerts involving the IP, as sender, as receiver (total = sum of both) |
| `flows_total`, `flows_as_src`, `flows_as_dst` | all flows involving the IP |
| `alert_rate` | `alerts_total` / `flows_total` |
| `true_positive_alerts`, `false_alarms` | alerts on attack flows, alerts on benign flows |
| `true_attack_flows`, `missed_attacks` | attack flows involving the IP; those that raised no alert |
| `top_alert_family` | most common family among its alerts (empty if it has no alerts) |
| `ips_are_simulated` | `True` for all 119 rows |

### 5.5 What we verified from the CSV
The notebook copy we received was **not executed** (no saved outputs) and `run_manifest.json` was **not** supplied. So **K, the calibration FPR and the 10 built-in checks are not on record**; do not say "all checks passed". What we could verify from the CSV alone:

| Check | Result |
|---|---|
| `alerts_total` summed over IPs = 2 × real alerts | 86,758 = 2 × 43,379 ✓ |
| `flows_total` summed over IPs = 2 × real flows | 99,290 = 2 × 49,645 ✓ |
| Roles | 100 device, 5 device_mirai_bot, 8 cloud_server, 6 attacker = 119 IPs ✓ |

**Derived stream numbers** (our arithmetic, not printed by the notebook; every flow and alert is counted for both its source and destination IP, so we halve the column sums):

| Quantity | Value |
|---|---|
| Flows in the stream | 49,645 (355 reference benign rows removed from the 50,000 loaded) |
| Benign flows / attack flows | 831 / 48,814 (the stream is **98% attacks**) |
| Alerts | 43,379 (TP 43,371, **FP 8**) |
| Missed attacks (FN) | 5,443 |
| Attack recall / false-alert rate on benign / precision | 0.889 / 0.0096 (8 of 831) / 0.9998 |

By role (column sums, so alerts are double-counted across roles):

| Role | IPs | Alerts | False alarms | Missed attacks |
|---|---|---|---|---|
| attacker | 6 | 43,090 | 0 | 2,882 |
| device | 100 | 40,896 | 8 | 5,132 |
| device_mirai_bot | 5 | 2,764 | 0 | 2,872 |
| cloud_server | 8 | 8 | 8 | 0 |

The 8 false alerts show up as 16 in the False alarms column, once at the device and once at the cloud server.

### 5.6 What is real and what is simulated — say this in the report
- **Real:** which flows alert. The detector runs on real CIC-IoT-2023 flow features and its reference rows are removed from the stream.
- **Simulated:** the IP addresses, the roles, who attacks whom, and the timestamps. The per-IP counts are therefore a **demo dataset for the dashboard, not a finding about the real testbed**.
- **Not checked:** whether the 50,000 streamed rows overlap the sealed reserve. The detector is not a Project 7 model, but if asked in the oral, say this was not checked.

---

## 6. Files

| File | What it is |
|---|---|
| `p7_alert_dashboard.html` | the dashboard, offline copy (hosted copy: link in section 2) |
| `CIC_IoT_2023_alerts_per_ip.ipynb` | notebook that produced the per-IP file (section 5), Colab |
| `alerts_per_ip.csv` | its output, 119 IPs, simulated |
| `p7env_PS_DSUTNetworkProjectMy_wor.txt` | `edge_sim.py` run log used for the edge table |
| `primary_validation_headline_metrics.csv`, `selected_thresholds.json`, `project_metadata.json`, `histgradientboosting.joblib` | from `project7_v13_outputs_20261211_225344.zip` |
| `validation_primary.parquet` | from `P7_V16_cache.zip` |
| `results/D_edge/d_c_export_parity_and_esp32_fit.csv` | from the handoff bundle: flash, RAM and alert agreement of the C export |

---

## 7. What changed while building the dashboard

| Version | Content | Decision |
|---|---|---|
| 1 | alert counts, alerts by attack type, top alerts by score, threshold slider with false alerts | first request |
| 2 | added per-device alerts (8 devices) and an editable SME cost case; added edge, model-comparison and defense panels | to match the project plan's step "alert dashboard: per-device alerts, SME cost case, report and oral defense" |
| 3 | **removed** per-device alerts and the cost case; added a one-line explanation under every column of the edge and model tables | the 8 devices were assigned at random by the dashboard builder, so they were invented; the cost inputs were unsourced |
| 4 | added per-IP alerts from section 5 | the notebook provides IPs, though simulated |
| 4 fixes | per-IP warning now names the detector; edge note warns that the scikit-learn "keeps up" flag on Pi profiles is unreliable; `anomaly` relabelled | accuracy |

---

## 8. Known issues and limitations (read before recording)

1. **Per-IP panel is simulated and from a different detector.** IPs, roles and victims are generated; the stream is 98% attacks (831 benign flows); the detector is a percentile envelope with IAT excluded. Say "demo dataset", not "finding".
2. **Per-IP counts are double-counted.** Each alert appears at its source and destination IP. Adding the Alerts column gives about twice the real 43,379. The real false-alert count is **8**, not 16. Eight false alarms on 831 benign flows give 0.96%, a very rough estimate.
3. **Three different recall numbers exist; always say which.** Model comparison table: HGB **0.905** (macro over fine labels, V13 headline). Dashboard recall card at the selected threshold: **87.7%** (average over the 7 attack families: DDoS, DoS, Mirai 100%; Recon 83.2%; Spoofing 79.2%; Web-based 73.4%; BruteForce 77.9%). Flow-weighted: 15,312 of 16,092 attack flows = **95.2%**. They are different averages of the same alerts.
4. **The slider is exploration, not tuning.** Only 0.661 is the protocol threshold (calibrated on TEST at 1% FPR). The page shows validation results at other thresholds for explanation only. **Do not choose a threshold from the slider** (runbook section 9: never tune thresholds on VALIDATION).
5. **The validation sample is not realistic.** It is about 61% attacks (16,092 of 26,482). False alerts here are small in number; at 99% benign traffic HGB precision is about 0.48 (runbook section 2). The first version's "false alerts per 100k" card was removed.
6. **Top alerts is a short list.** Only 170 flows are stored; at high thresholds the table can be short or empty.
7. **Edge table cautions.** The Pi and ESP32 times are estimates (assumed 3×/6×/10× slowdowns; ESP32 from a cycle model), never measured on a board. The C rows are fine. For the **scikit-learn rows on the Pi profiles**, p99 and "keeps up" are **not reliable** (the speed throttle fails on Windows, runbook known issue 1); only `ms/flow` is valid. The Pi profiles run scikit-learn with 4 threads, which is slower per flow than 1 thread (laptop 1 thread 1.5 ms, all threads 8.7 ms). The Pi Zero 2 C p99 of 104.9 ms is far above its 0.21 ms average and is unexplained; check it before quoting. Packet-to-feature extraction is not included.
8. **Not tested:** the builder did not open the page on a phone or in several browsers; the script was syntax-checked and every element it uses was confirmed to exist. It has not been run on uploaded unseen flows.
9. **Label to confirm:** "One-Class SVM (anomaly)" (section 4, step 5).

---

## 9. Using the dashboard in the demo (replaces the placeholder in runbook section 8.2, segment 6)

1. Open the HTML file. Say: "frozen HGB, scored once on the blind validation sample; nothing is scored live."
2. Show the four cards and the attack-type bars at the **selected threshold 0.661**: 15,415 alerts, 15,312 true, 103 false. Say which recall you quote (known issue 3).
3. Drag the slider down and up and show how the false-alert curve moves. Say that this is only to explain the trade-off, not to pick a threshold (known issue 4). Click "Reset to selected".
4. Tick "false alerts only" in Top alerts to show the highest-scoring benign flows.
5. Scroll to Per-IP alerts. Read the warning aloud: **simulated IPs, different detector, double-counted**. Filter to Attackers, then Devices: attackers send, devices are mostly targets.
6. Finish with the Edge table and the Defense notes.

**Wording to use and to avoid**

| Say | Do **not** say |
|---|---|
| "per-IP counts come from a simulated IP layout over real flow features" | "alerts per device in our network" or "the real testbed's IPs" |
| "the per-IP panel uses a separate benign-baseline detector, IAT excluded" | "the per-IP alerts are from our HGB model" |
| "HGB recall 0.905 (fine-label macro); 87.7% averaged over attack families at the selected threshold" | one recall number without saying how it is averaged |
| "8 false alerts in the per-IP stream, double-counted to 16 in the column" | "21 false alarms" or "16 false alarms" |
| "the slider shows the trade-off; the protocol threshold was fixed on TEST" | "we found the best threshold with the slider" |
| "estimated for the Pi and ESP32; C model checked against scikit-learn" | "measured on a Raspberry Pi / ESP32" |

---

## 10. Remaining work for the demo mark

| Item | What it involves | Owner |
|---|---|---|
| Unseen-data run | decide what counts as "unseen" (the sealed reserve is the cleanest, usable once); upload-and-score is not built | ____ |
| Explanation per alert | SHAP for a chosen alert (Test B code exists) | ____ |
| Real device IDs | only if raw PCAPs with IPs exist; otherwise keep the simulation label or state "no device IDs" as a limitation | ____ |
| Cost case | needs sourced assumptions (runbook section 7); the version built earlier used unsourced placeholders | ____ |
| Browser check | open the HTML on a phone and in two browsers before recording | ____ |
