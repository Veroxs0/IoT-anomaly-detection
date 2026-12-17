# CET433 Project 7 — Phase 2 plan and status

Last updated: 2026-12-12. Project: IoT anomaly detection for SMEs (CIC-IoT-2023, Hugging Face mirror `lacg030175/CIC-IoT-2023-neto-full`, config `random_3way`, pinned revision `bc3fc53b0537cf558f404cf379434b925d14233a`, CC BY 4.0).

## 1. Where we stand against the Phase 2 rubric (12 marks)

| Criterion | Marks | Status | Gap |
|---|---|---|---|
| Final models and improvement | 4 | Mostly done | 10 models compared with hash-grouped CV on train only. Baseline Logistic Regression: AP 0.953, recall 0.686 at 1% FPR. Selected HistGradientBoosting: AP 0.993, recall 0.905 at 1% FPR. |
| Evaluation, explainability, robustness | 3 | Half done | Threshold choice and prevalence analysis done. **SHAP not run yet.** Robustness is a single-seed, bounded-sample test. |
| Working prototype / demo | 2 | Not started | Only an alert CSV exists. Need an app that scores unseen data end to end. |
| Report and business case | 1.5 | Early | Only an auto-generated run log. Need a 10–15 page report, cost/deployment discussion, ethics statement. |
| Oral and individual contribution | 1.5 | Unknown | No repo (team decision). Each member must be able to explain their own part. |

## 2. Brief requirements with weak or missing evidence

1. **Attack type never seen in training.** Only evidence: Mirai held out, 100% detected, but Mirai resembles DDoS in TRAIN, so it is weak evidence. Leave-one-family-out (LOFO) was disabled in V13.
2. **Per-device anomaly models.** The dataset has no usable device/session IDs. Need a device-type proxy or a written justification.
3. **Edge-device speed test.** Only Colab CPU timings exist. Team has an ESP32 WROOM (about 520 KB RAM), which cannot run scikit-learn models directly.
4. **Unsupervised models are weak.** Isolation Forest recall 0.587 and the autoencoder 0.444 at 1% FPR, versus 0.905 for HGB. Report honestly as the supervised-vs-unsupervised finding.
5. **Robustness risk.** Under 5% Gaussian noise HGB's FPR jumps to 54%. Under 5% NaN corruption it rises to 7%. Needs a multi-seed rerun and a discussion.
6. **Open question:** V13 robustness table shows HGB clean-sample FPR 0.000 whereas validation FPR is 0.0099. Check before the oral.

## 3. Done so far

- Reviewed the brief, the three notebooks (V13 final, V13 evidence/EDA, V15 SHAP) and the V13 output zip.
- Built shared V16 tooling: every test writes `test_manifest.json` (pass/fail checks) plus CSVs, zipped for upload, so results can be validated from files.
- **Test A (smoke test): PASSED, 37/37 checks.** Pinned dataset reachable, all 10 models load, real rows score correctly (HGB ROC-AUC 0.9998 on a fresh 8,000-row sample), SHAP runs on the real HGB model, free Colab has 12.7 GB RAM and 2 CPUs. Streaming speed measured at about 220 rows/s (pessimistic, includes cold start).
- **Test A2 (data cache) notebook written and dry-run offline.** Awaiting a real run.

## 4. In progress

**Test A2: one-time data cache** (`P7_V16_A2_data_cache.ipynb`).
- Re-creates the exact V13 TRAIN / TEST / VALIDATION samples, saves them as Parquet to Google Drive (`p7_v16_cache`), then proves they match V13: per-fine-label counts equal V13's audit CSVs, row counts match, all 10 frozen models reproduce V13's validation recall and FPR, and the HGB threshold is re-derivable from TEST.
- Expected run time: probably 30–90 minutes, worst case about 3 hours. Finished partitions are saved, so it can resume after a disconnect.
- Sealed reserve is saved on Drive but never scored.

## 5. Remaining work

### Step 1 — missing experiments
- **Test B: SHAP and multi-seed robustness** (loads the cache). Waterfall plots for at least one false positive and one false negative, global importance, dependence plots. Robustness: noise and NaN corruption at several severities and several seeds on the full validation sample. Resolve the clean-sample FPR question.
- **Test C: LOFO and multi-seed stability** (loads the cache, chunked for free Colab). Hide each attack family in turn (BruteForce, DDoS, DoS, Recon, Spoofing, Web-based), retrain, measure detection of the hidden family for supervised and anomaly models. **Decision for the team:** which family becomes the headline "unseen attack" result. I will recommend one once the numbers exist.

### Step 2 — edge and per-device framing
- **Test D:** model size and latency table; export a small tree model to C code and check it fits ESP32 memory; optional timing sketch to flash on the ESP32 (team decision); CPU-limited emulation as a fallback. Label every result honestly (Colab CPU and ESP32 are not Raspberry Pi).
- Per-device framing: device-type proxy or justified deviation, written for the report.

### Later steps
- **Demo:** Streamlit or Colab app that takes a CSV of unseen flows, applies the frozen model and threshold, shows alert counts, top flows and a SHAP explanation.
- **Business case:** turn the prevalence tables into missed-attack cost versus analyst hours at 99% and 99.9% benign traffic, with sourced assumptions; name the customer (SME managed-IT provider).
- **Report:** 10–15 pages written by hand with the sections: problem and market, data and leak-free pipeline, models, evaluation, SHAP, robustness and LOFO, edge test, business case, limitations, ethics.
- **Oral preparation:** each member rehearses their own section, including the weak points in section 2.

## 6. Decisions pending from the team

- Deadline or defense date (changes how much is realistic).
- Who built which part (individual contribution is 1.5 marks).
- Headline unseen-attack family (after Test C).
- ESP32: flash a timing sketch or not (before Test D).
- GitHub: not creating a repo, per team decision. The brief lists a repo as a deliverable and marks contribution on commit history, so be ready to show another form of evidence.

## 7. How to run each test

1. Open Google Colab (free plan, CPU runtime). File → Upload notebook → pick the `.ipynb`.
2. Runtime → Run all. Keep the tab open.
3. When asked, upload `project7_v13_outputs_20261211_225344.zip` (A and A2 only). Test A2 also asks for Google Drive access.
4. The notebook downloads an `*_outputs.zip`. Send that file back.
5. If a notebook says "version mismatch": Runtime → Restart session, then run from the setup cell down (skip the install cell).

## 8. Key numbers to remember (V13)

- Validation, frozen 1%-FPR thresholds, macro attack recall: HGB 0.905, LightGBM 0.911, Random Forest 0.918, Logistic Regression 0.686, Isolation Forest 0.587, One-Class SVM 0.541, MLP autoencoder 0.444.
- Selected model HGB: serialized size 0.6 MB, 0.03 ms per record on Colab CPU.
- At 99% benign traffic HGB precision is about 0.48, so false alerts dominate; the business case must address this.
- Dataset caveat: the source split is row-random, with no device or session isolation. State this in the limitations.
