> **Layout note (16 Dec 2026).** This hand-over was written for the old bundle layout. In the organised repo: `notebooks_executed/` is `notebooks/tests/`; `results/` is `results/tests/`; `tooling/` is `tooling/`; `reference/` is `docs/handoff/` and `docs/brief/`; the V13 zip is `models/v13/` + `results/v13/`; the cache zip is `data/cache/`. It also predates `edge/` (simulator, C export, ESP32 sketches) and `dashboard/`. See `docs/REORGANIZATION_MAP.md` and each folder's `SUMMARY.md`.

# HANDOFF — CET433 Project 7 (IoT anomaly detection), Phase 2

**Read this first.** It is written for an AI assistant taking over mid-project from a previous Claude session. It contains everything needed to continue without the earlier conversation. Last updated 2026-12-12.

---

## 0. What the user needs from you (the short version)

The user is a student on a 3–4 person team doing course project 7 of CET433 (Selected Topics in Cyber, Fall 2026). Phase 1 (proposal + baseline) is done. **Phase 2 is worth 12 marks** and is what remains. Done so far: the evidence experiments (Step 1) and the edge/size/speed test (Step 2, Test D). Remaining: demo, alert dashboard, business case, report, oral preparation. The user wants to go **slowly, one step at a time**, and is under financial constraints (free tools only, no hardware beyond laptops — treat the ESP32 as unavailable).

User preferences observed:
- Free Claude plan, free Google Colab (CPU; 12.7 GB RAM, 2 CPUs). Has an **ESP32-WROOM** (not a Raspberry Pi). **No GitHub repo, and does not want one.**
- Wants: files to test when testing is needed, and **every test must write an output file you can check** (the pattern here: `test_manifest.json` with pass/fail checks + CSVs, zipped).
- Wants decisions explained in plain language when a choice needs to be made (he said "when you encounter something related to that, explain it to me and I can decide").
- Do not claim things you did not verify. Several earlier results were nearly misreported; the honest-numbers rule matters because the team defends orally.

## 1. The assignment (from the course brief — full text in `reference/course_brief_CET433_text.txt`)

Project 7: *IoT and Smart-Device Anomaly Detection for SMEs.* Customer: SME managed-IT provider / smart-building operator / home-router vendor. Datasets named: CIC-IoT-2023, TON_IoT, Bot-IoT.
Phase 2 (12 marks) rubric:

| Criterion | Marks | Notes |
|---|---|---|
| Final models and improvement | 4 | ≥3 algorithms, CV tuning, measurable gain over baseline |
| Evaluation, explainability, robustness | 3 | threshold for business cost, SHAP/LIME (≥1 FN and ≥1 FP), one adversarial or drift test |
| Working prototype/demo | 2 | runs end to end on unseen data (dashboard/API/notebook app) |
| Report and business case | 1.5 | 10–15 pages, limitations, deployment and cost, ethics statement |
| Oral + individual contribution | 1.5 | each member answers on own part |

Project-7-specific Phase 2 items: per-device anomaly models; **detection of an attack type never seen in training**; **model-size and speed test for an edge device (Raspberry Pi class)**; alert dashboard. Stretch: PCA plot of normal vs attack per device.
Other rules: public data only; one Pipeline per model, split before fit, fixed seed, documented leakage check; metrics = precision/recall/F1/confusion matrix + one business metric with stated assumptions.

## 2. The data and the frozen V13 results

- Dataset: **CIC-IoT-2023** via Hugging Face mirror `lacg030175/CIC-IoT-2023-neto-full`, config `random_3way` (canonical train/test/validation splits, CC BY 4.0), pinned revision `bc3fc53b0537cf558f404cf379434b925d14233a`. 46 numeric flow features; labels `Label` (34 fine labels), `attack_class` (family), `label` (binary).
- Families: Benign, BruteForce, DDoS, DoS, Recon, Spoofing, Web-based, and **Mirai (excluded from TRAIN/TEST on purpose; present only in VALIDATION)**.
- The team's earlier notebooks (user-supplied, not rewritten): `Project7_V13_Final.ipynb` (main pipeline), `Project7_V13_Evidence_EDA.ipynb`, `Project7_V15_SHAP_Robustness.ipynb` (never run), and the zip `project7_v13_outputs_20261211_225344.zip` (10 fitted models as `.joblib`, thresholds, metadata, audit CSVs, auto-report).
- V13 protocol (do not change): model selection by hash-grouped CV on TRAIN only; thresholds calibrated on TEST only at 1% benign FPR (`choose_macro_threshold`, equal-weight-per-fine-label recall); VALIDATION is blind and descriptive; a 25% "sealed reserve" of VALIDATION exists and **must not be scored**.
- Cached samples (reproduced exactly in Test A2, differences from V13 = 0.0): `train_pool.parquet` (50,693 rows), `train_balanced.parquet` (50,693; identical size to the pool because the attack quota cannot be filled, so "rebalancing" resamples nothing), `test_calibration.parquet` (33,643), `validation_primary.parquet` (26,482). Columns: 46 features + `raw_label`, `attack_family`, `is_attack`. The user holds `P7_V16_cache.zip` and a Drive folder `p7_v16_cache`.

V13 headline (frozen thresholds at 1% FPR, macro attack recall on primary validation): HGB 0.905 (selected), LightGBM 0.911, Random Forest 0.918, Extra Trees 0.865, MLP 0.801, Logistic Regression 0.686 (baseline), Isolation Forest 0.587, One-Class SVM 0.541, MLP autoencoder 0.444, Hybrid(HGB 0.9 + IF 0.1) 0.905. Grouped-CV AP: HGB 0.993 vs LR baseline 0.953. At 99% benign traffic HGB precision ≈ 0.48.

## 3. What was done in this session (tests A, A2, B, C)

All code lives in `tooling/`. Every test writes `test_manifest.json`. Results are in `results/`. Executed notebooks are in `notebooks_executed/`.

| Test | What | Result |
|---|---|---|
| **A** smoke | Colab env, HF access at pinned SHA, load all 10 models, score 8,000 streamed rows, tiny SHAP | **PASS 37/37.** HGB ROC-AUC 0.9998 on fresh sample. Streaming ~220 rows/s (pessimistic). |
| **A2** cache | Re-stream and rebuild exact V13 samples, save Parquet | **PASS 30/30.** All 10 models reproduce V13 recall/FPR with diff 0.0. Scans: TRAIN 8.6, TEST 5.2, VALIDATION 21.6 min (46.6 total). |
| **B** SHAP + robustness (run in the assistant's sandbox) | TreeSHAP on HGB, 5-seed × 4-severity noise/NaN tests on 4 models, evasion test, one-feature noise diagnostic | **PASS 30/30** |
| **C** ablation + LOFO + seeds (run in sandbox) | refit 5 models with/without `IAT`, leave-one-family-out, 5 seeds | **PASS 10/10** (checks: row counts, V13 reproduction, completeness, finiteness) |
| **D** edge size/speed (run in sandbox, Xeon 2.1 GHz, 1 thread) | size, latency, throughput of frozen models; small HGB/RF variants (size vs recall); HGB exported to C and verified against sklearn; ESP32 fit | **PASS 9/9** |

### Key findings (these change the report's story — verify in `results/` before quoting)

1. **`IAT` is a dataset artifact the model leans on.** HGB: IAT carries 57% of mean |SHAP|; top-5 features (IAT, rst_count, flow_duration, Header_Length, urg_count) carry 83%. IAT values form clusters: <1 s; ≈8.3×10⁷ (almost all DDoS, DoS, Mirai); ≈1.67×10⁸ (half of benign, plus much Recon/Spoofing/Web). 1.67×10⁸ is almost exactly 2 × 8.3×10⁷, which real inter-arrival times would not do. This looks like a capture/window artifact (hypothesis, not proven). Treat the wording in the report as "appears to be".
2. **Noise brittleness comes entirely from IAT.** 5% multiplicative noise on IAT alone: benign FPR 1% → 50% (HGB), 48% (RF). Noise on any other single feature: ≤1.1%. Even 1% noise gives 49%. Full-feature 5% noise: HGB FPR 50.7%, RF 47.4%, LR 2.6%, IF 1.4%. NaN corruption 5%: HGB FPR 6.6%, RF 3.5%.
3. **Removing IAT** (C1, thresholds recalibrated on TEST, 1% cap): HGB recall 0.905 → 0.822 (FPR 0.99% → 1.29%); RF 0.918 → 0.804; LR, IF, AE essentially unchanged. Under 5% noise FPR: HGB 50.7% → **3.8%**, RF 47.4% → **1.5%**, LR 2.6% → 10.2%. So: lower recall, much more robust. **No-IAT is a post-hoc variant** (decided after seeing validation); V13's selected model remains HGB with all 46 features by protocol.
4. **Evasion** (attacker moves top-k SHAP features toward benign median; unconstrained, so an upper bound): HGB macro recall 0.905 → 0.482 with top-5 features fully moved, → 0.148 with top-10. RF 0.918 → 0.772 / 0.520. IF drops less (0.587 → 0.467).
5. **Unseen families (LOFO)** — detection of the held-out family at 1% FPR (HGB all-46 / HGB no-IAT; seen-in-training rate in brackets):
   BruteForce 0.25 / 0.36 (0.78 / 0.51); DDoS 1.00 / 0.99; DoS 1.00 / 1.00; Recon 0.64 / 0.52 (0.83 / 0.66); Spoofing 0.58 / 0.15 (0.79 / 0.57); Web-based 0.76 / 0.47 (0.73 / 0.54).
   Interpretation: DDoS/DoS are "found" only because the other flood family stays in training (very similar), so they are **not** good evidence of zero-day ability. Hard families (Recon, Spoofing, BruteForce, Web-based) are caught only partly, and the benign-only detectors (IF, AE) catch ≤28% of them even when the model is ideal. Validation rows: Recon 2,410, Spoofing 1,350, Web-based 252, BruteForce 122 (the last two are too small for strong claims).
6. **Mirai** (never in TRAIN/TEST) is detected ~100% by HGB with or without IAT, and 99% by IF: genuinely flood-like, but it resembles DDoS, so it is not proof of zero-day capability.
7. **Earlier "clean FPR = 0.000" worry is resolved:** V13's robustness test used 250 benign rows; with 1% FPR that is 2.5 expected alerts, so 0 is plausible. On all 10,390 benign rows the FPR is 0.99%.
8. **Seed stability:** HGB/LR deterministic (std 0); RF recall std 0.003; IF 0.011; **MLP autoencoder std 0.05–0.11 → its results are unreliable**. Because the cached TRAIN pool equals the balanced sample, seeds change model randomness only.
9. **SHAP outputs** (HGB, all-46 model): waterfalls for a high-score false positive, a typical false positive, the lowest-score false negative (Recon-PortScan, p=0.003), a near-threshold missed Recon-OSScan, a near-threshold TP and TN, and a Mirai TP; false negatives are mostly Recon (405) and Spoofing (281), then Web-based (67), BruteForce (27); confusion on primary validation TN 10,287 / FP 103 / FN 780 / TP 15,312. Plain-language case text: `results/B_shap_robustness/case_explanations.md`; figures in `figures/`.
10. Supervised vs unsupervised framing for the report: supervised beats benign-only detectors by a wide margin (0.905 vs 0.587/0.444 recall at 1% FPR), but the detectors do not depend on IAT and are far less brittle under noise.

11. **Edge test (Test D, measured on a 2.1 GHz Xeon server core, ONE thread; not a Raspberry Pi):** frozen HGB = 1.49 MB uncompressed / **0.62 MB compressed** (the "0.6 MB" quoted in V13 is the compressed size), 1.6 ms per single flow, ~56,000 flows/s in batches of 1,000. Random Forest 16 MB, 3.5 ms; Isolation Forest 6 MB, 4.2 ms; Logistic Regression 4 KB, 0.4 ms; autoencoder 0.09 MB, 0.5 ms. A required load of 500 flows/s is assumed (not measured) — all models exceed it by >100x in batch mode on this machine.
12. **Size vs accuracy (HGB, all 46 features; recall at ~1% FPR on validation):** 25 trees x 15 leaves = 0.096 MB, recall 0.866; 50 x 31 = 0.23 MB, 0.888; 100 x 31 = 0.41 MB, 0.898; full 200 x 63 = 1.49 MB, 0.905. So a model 6x smaller keeps ~98% of the recall. No-IAT variants: 0.72 (10x15) ... 0.82 (full). Random Forest needs 16 MB for 0.918 (an RF with 20 trees is 1.5 MB for 0.895).
13. **C export (verified):** the generated C code for the full selected HGB (25,000 nodes, 9 bytes per node, ~220 KB flash) reproduces sklearn raw scores with max difference 7e-6 and identical alert decisions on 3,000 validation rows (with 5% random missing cells). Smaller exports (50x31 no-IAT, 25x15) also match. Average nodes visited per flow: 1,149 (full), 278, 101. **ESP32 numbers are estimates:** flash ~220 KB of ~1.2 MB default app partition; inference RAM ~0.4 KB; time estimate 0.29–0.72 ms per flow (60–150 cycles per node at 240 MHz) for the full model — to be labelled an estimate, since no ESP32 measurement exists. Pi-class scaling file multiplies measured times by 3/6/10x as an explicit ASSUMPTION. Feature extraction from packets (46 flow features) is NOT included in any timing.

## 4. Decisions pending for the team (explain these plainly to the user)

1. **Headline "unseen attack" family.** Recommendation: **Recon** (2,410 validation rows, hard family, honest result 64% unseen vs 83% seen), mention **Spoofing** (1,350 rows) as second; report DDoS/DoS as "easy because a similar family remains"; state BruteForce/Web-based are too small for strong claims. Mirai stays as a separate flood-type diagnostic.
2. **Which model is presented as final.** Options: (a) V13 HGB with all 46 features (selected by protocol, highest recall, but depends on a likely artifact and collapses under tiny noise); (b) a no-IAT HGB as a robust deployment candidate (post-hoc; lower recall); (c) present (a) as the protocol result and (b) as the improvement found by explainability — recommended, with the noise-FPR numbers as the evidence.
3. **Edge test: DONE (Test D)** with laptop/server measurements + verified C export. The user says they have no hardware beyond laptops, so ESP32 timing stays an estimate and the report must say "measured on a server CPU core with one thread, not a Raspberry Pi".
4. **Per-device models:** the dataset has no usable device/session ID. Either use device-type proxies or justify the deviation in the report.
5. Deadline/defense date and who built which part: **still unknown — ask**.

## 5. Remaining work (in priority order)

1. ~~Test D~~ done. (Optional extra: SHAP on the no-IAT HGB.)
2. **Demo (next, user wants to go slowly):** the brief's requirement is only that it "runs end to end on unseen data: dashboard, API or notebook app" (2 marks; Project 7 also lists an "alert dashboard"). Recommended free workaround: ONE Colab notebook app: upload CSV (or built-in sample) -> frozen model + threshold -> alert dashboard (counts, by attack type, top alerts, threshold slider with false alerts per 100k, SHAP for a chosen alert, cost box). Alternatives: Streamlit on a laptop (free), Hugging Face Spaces (free, needs account). Open questions put to the user and NOT yet answered: where they will present (online/offline) and what counts as unseen data (the sealed reserve of 8,828 rows is the cleanest 'unseen' set, usable once; file `validation_sealed_DO_NOT_SCORE.parquet` exists only in the user's Drive cache folder). Original idea: Streamlit or Colab app taking a CSV of unseen flows → frozen model + threshold → alert counts, top alerts, SHAP explanation for a selected alert. Use `demo_alert_examples_no_ground_truth.csv`-style output. Build on cached validation data; keep sealed reserve unscored.
3. **Business case:** convert prevalence tables (`prevalence_evaluation_with_bootstrap_ci.csv` in V13 zip) into cost: missed-attack cost vs analyst minutes per false alert at 99% and 99.9% benign; named customer (SME managed-IT provider); assumptions must be stated and sourced; V13's costs (FP=1, FN=10) are illustrative only.
4. **Report (10–15 pages, hand-written, ideally a Docs artifact):** problem and market, data and leakage-safe pipeline, models and baseline gain, evaluation and threshold, SHAP, robustness and evasion, IAT finding, LOFO, edge, business case, limitations (row-random split, no device/session isolation, IAT artifact, Colab≠edge, small BruteForce/Web samples, AE instability), ethics statement (public data, no live-network capture, false-alert burden).
5. **Oral prep:** a Q&A cheat-sheet per team member; weak points listed above.

## 6. How the tooling works (so you can rebuild or extend)

- `tooling/common.py` — shared block pasted into every notebook (version guard sklearn==1.6.1 / datasets==4.8.5, `Manifest` class, V13 classes needed to unpickle models, scoring helpers, `sample_partition`, `choose_macro_threshold`, `open_cache`).
- `tooling/test*_body.py` — percent-format sources (`# %%` cells; `#COMMON#` marks where common.py is injected; `# %% [install]` cells are Colab-only).
- `tooling/build_nb.py body.py out.ipynb` builds a notebook. `tooling/run_nb.py in.ipynb out.ipynb` executes it headlessly (skips the install cell) — needs env vars `P7_LOCAL_TEST=1`, `P7_V13_ZIP`, `P7_OUT`, `P7_CACHE`, `MPLBACKEND=Agg`. `tooling/local_runner.py` is an offline dry-run with a fake Hugging Face stream (developer-only).
- Environment: Python 3.13 venv with `tooling/pinned_requirements.txt`. **The models are pickles from scikit-learn 1.6.1; other versions will break or silently differ.** Class `FiniteValueEncoder` and function `signed_log1p` must exist in `__main__` before `joblib.load`.
- Model bundles are dicts: `{'algorithm','kind','model'(Pipeline),'candidate_name', ...}`; `kind` ∈ probability / anomaly / reconstruction / hybrid. Score with `score_candidate`. Anomaly score = −decision_function.
- Selected configurations: LR C=1.0; RF 80 trees depth 22; HGB lr 0.05, 63 leaves, 200 iterations, class_weight balanced; IF 80 trees max_samples 4096; AE MLPRegressor (64,16,64) alpha 0.001. A full 5-model refit takes ~8 s.

## 7. Pitfalls already hit (don't repeat)

- Colab preloads `datasets` 5.x; the notebooks' install cell now restarts the session when versions mismatch. Streaming order may differ across `datasets` versions, so versions stay pinned.
- The assistant's sandbox cannot reach huggingface.co (proxy 403). Anything needing the raw dataset must run in Colab; anything on the cache can run anywhere.
- Don't launch long jobs with `&` inside a `&&` chain (the variables are lost); use `nohup setsid ... &`. Two concurrent runs overwrote the same checkpoint files once.
- Don't tune thresholds or choose models on VALIDATION; no-IAT is therefore labelled post-hoc.
- Do not quote the one-seed V13 robustness numbers; use Test B's five-seed full-validation numbers.

## 8. Files the user must also supply to a new AI

`project7_v13_outputs_20261211_225344.zip` (models), `P7_V16_cache.zip` (cached data), the CET433 brief PDF, and the three original notebooks. Everything else is in this bundle.

## 9. Bundle map

```
HANDOFF.md                         this file
notebooks_executed/                A, A2 (Colab originals), B and C (EXECUTED with outputs)
results/A_smoke, A2_cache          Colab test outputs (manifests, reproduction table)
results/B_shap_robustness/         manifest, SHAP CSVs + figures, robustness_*, evasion_results, noise_one_feature_at_a_time, case_explanations.md
results/C_iat_lofo_seeds/          manifest, c1_* ablation, c2_lofo_results, c3_seed_*, summary figure
results/D_edge/                    manifest, d_size_speed_accuracy_table.csv, figure, c_export/*.c (generated C code), parity + ESP32 fit CSV, Pi scaling ASSUMPTION CSV
tooling/                           common.py, build/run scripts, notebook sources, pinned_requirements.txt
reference/                         course brief text, V13 auto report + metadata, earlier plan/status
```
