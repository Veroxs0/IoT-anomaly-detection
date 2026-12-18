# CET433 Project 7 — IoT and Smart-Device Anomaly Detection for SMEs

## Final written report (Phase 2)

**Course:** CET433 — Selected Topics in Cyber, Fall 2026
**Project:** Project 7, IoT and Smart-Device Anomaly Detection for SMEs
**Status of submission details:** defence date, format and presenter allocation are **to be confirmed (TBC)** by the team; no date or format is assumed in this document.
**Companion documents:** `docs/report/BUSINESS_CASE.md` (separate file) and `docs/report/DECISIONS_PLAIN_ENGLISH.md`.

> **Evidence rule used throughout this report.** Every number below is either (a) a value read from a file in this repository, named at the point of use, or (b) a value from a source listed in the References section. Arithmetic is labelled as arithmetic. No cost, date, or result has been invented. Where the repository contains a weaker form of evidence (estimate, assumption, simulation, or post-hoc variant), the weaker word is used.

---

<!-- PAGE 1 / 12 -->

## 1. Executive summary

This project asks whether a small business (SME) can run useful network-anomaly detection on cheap hardware. The system uses the public CIC-IoT-2023 dataset (Hugging Face mirror `lacg030175/CIC-IoT-2023-neto-full`, config `random_3way`, pinned revision `bc3fc53b0537cf558f404cf379434b925d14233a`) and a frozen protocol called V13. Under V13, algorithms are selected by hash-grouped cross-validation on TRAIN only; the decision threshold is fixed on TEST at a cap of 1% benign false alarms; VALIDATION is blind; and 25% of VALIDATION (8,828 rows) is sealed and never scored.

The selected model is HistGradientBoosting (HGB, `lr=0.05, leaves=63`). On the blind primary VALIDATION sample it reaches **macro attack recall 0.905** (95% CI 0.892–0.917) at an unweighted benign false-alarm rate of **0.991%**. Ten algorithms were compared. Logistic Regression, the simple baseline, reaches 0.686 macro recall at a comparable false-alarm rate; HGB is therefore 0.219 absolute (about 32%) above the baseline on that metric (`results/v13/primary_validation_headline_metrics.csv`). Random Forest is slightly higher on validation recall (0.918) but HGB was the configuration selected by the pre-declared TRAIN-only rule, and HGB is the model that was exported to C.

Explainability (SHAP) was produced for false positives and false negatives, and one robustness test changed a single feature. That feature, inter-arrival time (`IAT`), carries about 57% of the model's attention: adding 5% noise to it alone raises the benign false-alarm rate from about 1% to about 50%. A no-IAT variant, built **after** V13 and therefore reported only as a robustness result, lowers false alarms to about 4% but reduces recall from 0.905 to about 0.822. On families held out of training, detection varies widely; the repository recommends **Recon** as the headline unseen example, because BruteForce (122 rows) and Web-based (252 rows) are too small and the DDoS/DoS results are inflated by sibling flood families remaining in training.

The exported HGB uses 225,662 bytes of flash and 404 bytes of RAM for inference; its alerts match scikit-learn on all 3,000 tested flows (max score difference 6.9e-6) (`results/tests/D_edge/d_c_export_parity_and_esp32_fit.csv`). The team decided on 12 December 2026 **not to flash the ESP32**. All edge numbers are therefore a simulated ESP32 and modelled Raspberry Pi slowdowns, run on a laptop. The dashboard is a static page reading precomputed CSVs; the per-IP table is explicitly simulated and uses a different detector. These limits are stated plainly in Section 11 and are not presented as deployment evidence.

---

<!-- PAGE 2 / 12 -->

## 2. Brief requirements and how this report answers them

| Brief requirement (pages 1–2 of the course brief) | Where answered here |
|---|---|
| Problem and market case; named customer; cost of the threat; success metric defined up front | Section 3; costs and benchmark in `docs/report/BUSINESS_CASE.md` |
| Dataset source and licence; EDA; cleaning; split before fit; imbalance handling | Section 4; source/licence also in the business case |
| Working baseline; confusion matrix; precision, recall, F1; justified metric choice | Section 5 |
| At least 3 algorithms compared; cross-validated tuning; measurable gain | Section 6 (10 algorithms compared) |
| Threshold choice for the business cost; SHAP for one FP and one FN; one adversarial/drift test | Sections 7 and 8 |
| Working prototype/demo on unseen data | Section 10 (states exactly what exists and what is simulated) |
| Report, limitations, deployment/cost, ethics statement | Sections 11–12 and the separate business case |
| Individual oral and contribution | Not prepared in this document; the team's disclosure table remains in `README.md`, section 9 |

The brief's rule that no traffic may be captured or attacked on a network the team does not own is satisfied: all data come from a public, licensed dataset and all "networks" in the per-IP panel are generated, not real (`results/per_ip/run_manifest.json`, field `ips_are_simulated: true`).

## 3. Problem and market case

The course brief names the customer for Project 7 as an SME managed-IT provider, a smart-building operator, or a home-router vendor. The stated need is cheap, lightweight detection that runs on small devices and can work when no labelled attacks are available.

The cost side is documented in the separate business case using sourced figures only: IBM's *Cost of a Data Breach Report 2026* places the global average cost of a data breach at **USD 4.99 million**, a 12% increase on the previous year; the U.S. Bureau of Labor Statistics gives a May 2025 median pay of **USD 129,180 per year (USD 62.11 per hour)** for information security analysts; Raspberry Pi's own December 2025 price notice lists current Pi 5 list prices from **USD 45 (1 GB) to USD 145 (16 GB)**. These are benchmarks, not a forecast for any particular SME.

**Success metric fixed before final evaluation.** The primary metric is macro attack recall (equal weight across attack fine labels) subject to a benign false-alarm cap of 1%, measured on blind VALIDATION. Average precision and flow-weighted recall are reported as secondary metrics. Accuracy is explicitly not used as the headline because the observed VALIDATION scan mix is 97.7% attack, which would make accuracy misleading (`results/v13/final_project_report.md`, "Source-mix weighted diagnostic").

---

<!-- PAGE 3 / 12 -->

## 4. Data, licence and preprocessing

**Source and licence.** The dataset is CIC-IoT-2023, mirrored on Hugging Face as `lacg030175/CIC-IoT-2023-neto-full`, config `random_3way`; the dataset card states licence **CC BY 4.0**, and the original dataset is published by the Canadian Institute for Cybersecurity at the University of New Brunswick. The run is pinned to revision `bc3fc53b0537cf558f404cf379434b925d14233a` (`results/v13/final_project_report.md`; Hugging Face dataset card). Each row is one network flow described by 46 numeric features.

**Partitions.** The canonical `random_3way` TRAIN/TEST/VALIDATION partitions are used as supplied; the notebook does not merge rows and create a new random split after cleaning. The scan budget emitted 1,000,000 TRAIN, 600,000 TEST and 600,000 VALIDATION rows; after retention the sets contain 50,693 / 33,643 / 35,310 rows. The retained VALIDATION primary sample used by the dashboard has 26,482 rows: 10,390 benign and 16,092 attack (`results/dashboard/dashboard_meta.json`).

**Class imbalance.** TRAIN was balanced toward 40% benign by capping the benign reservoir at 25,000 and evenly sampling retained attack fine labels; the observed balanced TRAIN benign fraction was 49.316%. The natural source mix is heavily skewed (VALIDATION scan: 2.309% benign, 97.691% attack), which is why macro weighting and an explicit prevalence analysis are used instead of raw accuracy.

**Leakage controls.** V13 uses repeated exact-vector-hash `StratifiedGroupKFold` (3 folds, 3 repeats) on balanced TRAIN only; incomplete candidate fold sets are excluded. Cleaning and filtering are applied independently inside each pre-existing partition. A 25% stratified **sealed reserve** of VALIDATION (8,828 rows) is excluded from scoring and is not used by the dashboard build. The report states the limit plainly: the source split is row-random and lacks trustworthy device or capture-session identifiers, so hash-grouped CV reduces exact repeated-vector overlap but does not prove device or session independence (`results/v13/final_project_report.md`, "Split integrity and limits").

**The built-in unseen example.** Mirai is absent from TRAIN and TEST and appears only in VALIDATION, where the selected model detects all 2,025 Mirai flows in the primary sample (`results/v13/primary_validation_by_family.csv`).

---

<!-- PAGE 4 / 12 -->

## 5. Baseline, metrics and confusion matrix

The baseline is **Logistic Regression (`C=1.0`)**, the simple, sensible model named in the brief. On blind VALIDATION at the frozen 1% false-alarm threshold it reaches macro attack recall 0.686 (95% CI 0.675–0.698), benign false-alarm rate 1.049%, and macro-weighted average precision 0.955 (`results/v13/primary_validation_headline_metrics.csv`). It is a genuine baseline: the threshold was calibrated on TEST only and never chosen using VALIDATION.

The selected HGB, evaluated on the same primary VALIDATION sample at threshold **0.6609733700752258**, produces the following 26,482-row confusion matrix (`results/dashboard/dashboard_meta.json`):

|  | Predicted benign | Predicted attack | Total |
|---|---|---|---|
| **Actual benign** | TN 10,287 | FP 103 | 10,390 |
| **Actual attack** | FN 780 | TP 15,312 | 16,092 |
| **Total** | 11,067 | 15,415 | 26,482 |

From those counts (arithmetic, not new measurements):

- Benign false-alarm rate = 103 / 10,390 = **0.991%** (matches the reported 0.009913).
- Precision = 15,312 / 15,415 = **0.9933**.
- Flow-weighted recall = 15,312 / 16,092 = **0.9515**.
- F1 = 2×15,312 / (2×15,312 + 103 + 780) = **0.9720**.
- Alert rate on this sample = 15,415 / 26,482 = **58.2%**.

**Why recall and F1, not accuracy.** With 97.7% attack in the source scan, a trivial "always attack" classifier would score about 97.7% accuracy on source-mix data. The headline instead holds benign false alarms at or below 1% and reports recall across attack types, which is what an SME with no security staff actually needs: few useless alerts, and a stated detection rate per attack family.

**Three recall numbers must not be confused.** (1) **0.905** is macro recall averaged over attack fine labels — the V13 headline. (2) **0.9515** is flow-weighted recall (15,312 of 16,092 attack flows). (3) **0.8767** is the unweighted average of the seven family detection rates at the selected threshold. All three are correct for different questions; this report uses 0.905 as the headline and names the other two whenever they appear.

---

<!-- PAGE 5 / 12 -->

## 6. Final models and measurable improvement

Ten algorithms were evaluated under the same protocol: Extra Trees, HistGradientBoosting, Isolation Forest, LightGBM, Logistic Regression, MLP Autoencoder, MLPClassifier, Random Forest, One-Class SVM (named `anomaly` in the tables) and a Hybrid model. Selection used repeated hash-grouped CV on TRAIN only; no VALIDATION metric was used to choose an algorithm, configuration, feature or threshold (`results/v13/final_project_report.md`).

| Algorithm | TRAIN-only grouped CV AP | Blind VALIDATION macro recall | Benign FPR |
|---|---|---|---|
| HistGradientBoosting (selected) | 0.99308 | **0.905** | 0.991% |
| LightGBM | 0.99305 | 0.911 | 0.895% |
| Hybrid (weight 0.9) | 0.99302 | 0.905 | 0.972% |
| Random Forest | 0.99176 | 0.918 | 1.049% |
| Extra Trees | 0.98699 | 0.865 | 0.789% |
| MLPClassifier | 0.97295 | 0.801 | 1.136% |
| Logistic Regression (baseline) | 0.95253 | 0.686 | 1.049% |
| Isolation Forest | 0.92149 | 0.587 | 1.011% |
| MLP Autoencoder | 0.88167 | 0.444 | 1.097% |
| One-Class SVM (`anomaly`) | 0.88152 | 0.541 | 1.213% |

**Selection justification.** HGB and LightGBM are effectively tied on TRAIN grouped-CV average precision (0.99308 vs 0.99305), and the run report records that the selection was "within empirical fold-variability band" and made by the pre-declared simplicity/speed heuristic. Random Forest's validation recall of 0.918 is slightly above HGB's 0.905; this is reported rather than hidden. HGB is retained as the final model because it is the protocol's pre-declared choice and the one exported to C, and its TRAIN-to-CV average-precision gap is small (1.00000 to 0.99308).

**Measurable gain over the baseline.** HGB macro recall 0.905 versus Logistic Regression 0.686 is **+0.219 absolute (about +32% relative)** at comparable benign false-alarm rates. Against the stronger supervised comparator Random Forest, HGB is 0.013 lower; the improvement claim is therefore made against the baseline and unlabeled/anomaly-only approaches, not against Random Forest.

---

<!-- PAGE 6 / 12 -->

## 7. Threshold choice and the business metric

The operating threshold **0.6609733700752258** was calibrated on TEST only so that at most 1% of benign TEST flows would be flagged. It was not adjusted using VALIDATION. On blind VALIDATION the resulting benign false-alarm rate is 0.991%, confirming the cap transferred. The dashboard's threshold slider is a teaching aid that reads precomputed offline CSVs; the repository states explicitly that it must never be used to pick a threshold (`results/dashboard/threshold_sweep.csv`, selected row; `results/dashboard/dashboard_meta.json`).

The brief requires one business metric with stated assumptions. The chosen metric is **analyst triage hours** — the number of hours an analyst would spend reviewing alerts, valued at a sourced wage. The measured alert counts and the sourced wage are given in `docs/report/BUSINESS_CASE.md`; the time-per-alert input is left as a named variable for the SME to supply, because no sourced value exists for it and the earlier illustrative "false positive = 1, false negative = 10" figures in the V13 notebook are explicitly illustrative and are **not** used. This keeps the business case evidence-only.

---

<!-- PAGE 7 / 12 -->

## 8. Explainability: SHAP cases

Test B produced SHAP explanations in attack-probability space for selected cases, using HGB with a benign reference base value of 0.0422 and the decision threshold 0.6610 (`results/tests/B_shap_robustness/case_explanations.md`). The brief asks for at least one false positive and one false negative; both are available, plus near-threshold true cases.

**False positive (benign row 20308, score 0.9985).** The benign flow was pushed toward ATTACK mainly by `IAT` (+0.344), `rst_count = 0` (+0.249) and `urg_count = 0` (+0.099). Small pushes toward BENIGN (`syn_count`, `Tot sum`) did not outweigh them. Interpretation: an unusual inter-arrival time combined with a zero flag count looks attack-like to the model.

**False positive (benign row 15305, score 0.8201).** Main pushes: `flow_duration` (+0.369), `IAT` (+0.340), `rst_count = 525` (+0.052); `Rate`, `Protocol Type` and `syn_count` pushed back toward benign.

**False negative (Recon-PortScan row 12077, score 0.0031).** The true attack was pushed toward BENIGN mainly by `rst_count = 3708` (−0.035), `urg_count = 166.7` (−0.009) and `HTTP = 0` (−0.002); the attack-supporting contributions (`IAT`, `syn_count`, `Rate`) were tiny (+0.004, +0.004, +0.001). This is a low-confidence miss, not a borderline decision.

**False negative near the boundary (Recon-OSScan row 7201, score 0.6592).** Just below the 0.6610 threshold. `IAT` (+0.356), `flow_duration` (+0.326) and `rst_count` (+0.108) pushed toward ATTACK, but `Rate` (−0.048), `Header_Length` (−0.025) and `Covariance` (−0.023) kept it below the cut. This is the more instructive miss: a small feature shift would cross the threshold.

**Near-threshold true cases.** Row 10449 (DNS_Spoofing, 0.6610) and row 8961 (benign, 0.6587) sit on opposite sides of the same threshold, and the highest-scoring Mirai flow (row 14452, 0.9999) is driven by `IAT = 8.369e7` (+0.536). Across these cases `IAT` recurs as the dominant contributor, which links directly to the robustness finding in the next section.

---

<!-- PAGE 8 / 12 -->

## 9. Robustness: noise, drift and IAT dependence

Test B ran a single-feature noise test and Test C examined seed stability and feature removal. The results are consistent across the stored CSVs described below.

**Noise test.** Adding 5% noise to `IAT` alone raises the benign false-alarm rate from about 1% to about 50% for both HGB and Random Forest. This is the brief's adversarial/drift test: it is a deliberate change to one feature at inference time, not a retraining change.

**Attention concentration.** `IAT` carries about 57% of the model's attention (Test B). The feature values cluster around roughly 8.3e7 and 1.67e8, which the repository records as a *hypothesis* consistent with a capture artefact — it is not proven (`README.md`, section 7, item 8).

**Post-hoc no-IAT variant.** Removing `IAT` and refitting produces a model with lower sensitivity: benign false alarms fall to about 4%, but macro recall drops from 0.905 to about 0.822. This model was constructed **after** V13, so it is reported as a robustness improvement only and never as the selected protocol model. `results/tests/D_edge/d_c_export_parity_and_esp32_fit.csv` shows the smaller variant also exports to 27,806 bytes of flash and 400 bytes of RAM.

**Seed stability.** Test C is recorded as PASS 10/10 with fixed seed 42 and repeated configurations (`TIMELINE.md`, 12 Dec row for Test C).

**What this means for the SME.** The detector works well on data resembling the capture, but a single timing feature dominates its decisions. A deployment should monitor `IAT` distribution and be prepared to use the no-IAT variant if timing behaviour differs from the dataset. This is a genuine weakness and is stated as such.

---

<!-- PAGE 9 / 12 -->

## 10. Unseen attack families

The brief asks for detection of an attack type never seen in training. V13 supplies one such case by construction (Mirai is only in VALIDATION, detected at 1.00); Test C goes further by holding out each family in turn and retraining without it. Leave-one-family-out detection rates for HGB with all 46 features (`results/tests/C_iat_lofo_seeds/c2_lofo_results.csv`) are:

| Held-out family | Rows in VALIDATION | Detected when unseen | Detected when seen | Drop |
|---|---|---|---|---|
| Recon | 2,410 | **0.644** | 0.832 | 0.188 |
| Spoofing | 1,350 | 0.581 | 0.792 | 0.211 |
| Web-based | 252 | 0.758 | 0.734 | −0.024 |
| BruteForce | 122 | 0.246 | 0.779 | 0.533 |
| DDoS | 7,233 | 1.000 | 1.000 | 0.000 |
| DoS | 2,700 | 1.000 | 1.000 | 0.000 |

**Headline choice.** The repository recommends **Recon** as the headline unseen example: it has a meaningful number of rows (2,410), a substantial and interpretable drop (0.832 seen to 0.644 unseen), and Spoofing (1,350 rows, 0.792 to 0.581) as a second example. BruteForce (122 rows) and Web-based (252 rows) are too small to headline. DDoS and DoS showing 1.00 is not evidence of general unseen detection, because sibling flood families remain in training (`README.md`, section 7, item 9). Mirai remains the cleanest protocol-level unseen case, since it is absent from both TRAIN and TEST.

**Honest reading.** Unseen-family detection is real but uneven. Roughly two-thirds of held-out Recon flows are still caught, while only about a quarter of held-out BruteForce flows are. The system should be presented as useful but not complete for novel attacks.

---

<!-- PAGE 10 / 12 -->

## 11. Prototype, edge fit and limits

**Dashboard.** The current dashboard is a static HTML page served by a local Python server. It reads precomputed CSVs from `results/dashboard/`, `results/per_ip/`, `results/v13/` and `results/edge/`; it does not score flows in the browser. At the selected threshold it shows the 26,482-row confusion matrix from Section 5. Build data are regenerated by `dashboard/build_dashboard_data.py` (11 checks; the files are already in the repo).

**Per-IP panel — simulated.** The CIC-IoT-2023 features contain no IP addresses. The addresses (`192.168.1.x`, `203.0.113.x`, `198.51.100.x`) and device roles were generated; each alert is counted at both source and destination, so counts are double-counted; and the detector is a benign percentile envelope (six features outside the 1–99% range, `IAT` excluded), **not** the HGB model. The stored run (12 Dec, 10/10 checks) streamed 49,645 flows and produced 43,379 alerts (8 false alerts). The wording to use is "demo dataset", never "alerts in our network" (`results/per_ip/run_manifest.json`).

**Edge fit.** The selected HGB exports to C with 200 trees, 25,000 nodes, 39 model inputs after variance filtering, 225,662 bytes of flash and 404 bytes of RAM for inference. It fits the ESP32 default app partition (1.2 MB). Scores differ from scikit-learn by at most 6.9e-6 and alert decisions agree on 100% of 3,000 flows, including with 5% missing cells; the average number of visited nodes is 1,148.7 per flow (`results/tests/D_edge/d_c_export_parity_and_esp32_fit.csv`). On the team laptop the C model takes about 0.001–0.02 ms per flow and the scikit-learn per-flow path about 1.5 ms single-threaded, with packet-to-feature extraction not included.

**ESP32 status.** On 12 December 2026 the team decided **not to flash** the ESP32. The simulated-ESP32 estimate is 0.287–0.718 ms per flow (cycle model: visited nodes × 60–150 CPU cycles at 240 MHz). Raspberry Pi figures are modelled 3×/6×/10× slowdowns, not measurements. The three ESP32 sketches were compiled on a PC with a stand-in for Arduino functions, not with the real ESP32 toolchain. "Keeps up" is defined in the runbook as device busy under 95% and p99 latency under 1 s at an *assumed* 500 flows/s.

**Additional limits that must stay visible.** The Windows CPU-throttle self-test did not achieve requested CPU shares (0.5/0.2/0.1 requested versus 0.015/0.861/0.917 achieved), so Python "Pi-like" rows from that machine are not trustworthy; only the C rows (measured time × assumed slowdown) are unaffected. The per-IP stream may overlap the sealed reserve by an estimated 650–750 rows; this has not been measured. Training code is not in this repository, so the pipeline can only re-evaluate the frozen models. There is no inference API, no external or time-separated validation, and no deployable product.

---

<!-- PAGE 11 / 12 -->

## 12. Ethics statement and conclusion

**Ethics and compliance.** The work uses only a public, licensed dataset (CC BY 4.0, CIC-IoT-2023 via the named Hugging Face mirror) and cites both the mirror and the original publisher. No traffic was captured and no attack was run on a network the team does not own. The per-IP addresses are generated documentation ranges and are labelled as simulated; this report never represents them as real traffic. The model's false positives and false negatives are shown with SHAP rather than hidden, and every estimate, assumption and post-hoc variant is named as such. The course brief's AI-use policy applies: the team's per-member contribution table in `README.md` section 9 is still to be completed honestly before submission.

**Conclusion.** The project meets the technical core of Phase 2: a leak-controlled protocol, a blind evaluation with a stated false-alarm budget, ten compared algorithms, a clear gain over the baseline, SHAP explanations, a drift test, unseen-family evidence, a compact C export, and a working local dashboard. It does **not** yet constitute a deployable SME product. The dominant technical weakness is dependence on `IAT`; the dominant evidence weakness is that edge and per-IP results are simulated rather than measured on real hardware or real addresses. The business case in the companion file deliberately uses only sourced unit costs and leaves the one unsourced input (analyst time per alert) as a named variable to be supplied by the customer.

**What remains, in priority order:** (1) confirm the defence date, format and presenters (all TBC); (2) complete the business case with the customer's own time-per-alert figure; (3) decide and state the headline unseen family (recommended: Recon) and the final-model story (V13 HGB as protocol result, no-IAT as post-hoc robustness); (4) finish the team/AI-use disclosure table; (5) decide whether the ESP32 stays unflashed (the 12 December decision) and keep the README consistent with that decision. The unseen-data demo extension and oral preparation are out of scope for this document.

---

<!-- PAGE 12 / 12 -->

## References

**Course and dataset**

1. CET433 Project Ideas, pages 1, 2 and 9 (`docs/brief/CET433_Project_Ideas_pages_1_2_9.pdf`).
2. Hugging Face dataset card, `lacg030175/CIC-IoT-2023-neto-full` — licence CC BY 4.0, config `random_3way`, 46.7M rows: https://huggingface.co/datasets/lacg030175/CIC-IoT-2023-neto-full
3. Canadian Institute for Cybersecurity, University of New Brunswick, IoT Dataset 2023: https://www.unb.ca/cic/datasets/iotdataset-2023.html

**Repository evidence (paths relative to the project root)**

4. `results/v13/final_project_report.md` — V13 protocol, partitions, selection, thresholds, intervals.
5. `results/v13/primary_validation_headline_metrics.csv` — headline metrics for all ten algorithms.
6. `results/v13/primary_validation_by_family.csv` — family detection rates and sample sizes.
7. `results/dashboard/dashboard_meta.json` — confusion matrix, threshold, alert count.
8. `results/dashboard/threshold_sweep.csv` — selected threshold row and false-alert counts.
9. `results/per_ip/run_manifest.json` — simulated IPs, separate detector, stream metrics.
10. `results/tests/B_shap_robustness/case_explanations.md` — SHAP false-positive/false-negative cases.
11. `results/tests/C_iat_lofo_seeds/c2_lofo_results.csv` — leave-one-family-out detection rates.
12. `results/tests/D_edge/d_c_export_parity_and_esp32_fit.csv` — flash/RAM, parity, ESP32 estimate.
13. `README.md`, `TIMELINE.md`, `DIFFERENCES.md` — decisions, dates and stated limits.

**External cost benchmarks** (used only in `docs/report/BUSINESS_CASE.md`)

14. IBM, *Cost of a Data Breach Report 2026* — global average USD 4.99M: https://www.ibm.com/reports/data-breach
15. U.S. Bureau of Labor Statistics, Occupational Outlook Handbook, Information Security Analysts — May 2025 median USD 129,180/year and USD 62.11/hour: https://www.bls.gov/ooh/computer-and-information-technology/information-security-analysts.htm
16. Raspberry Pi, "1GB Raspberry Pi 5 now available at $45, and memory-driven price rises", 1 Dec 2025 — current Pi 5 list prices: https://www.raspberrypi.com/news/1gb-raspberry-pi-5-now-available-at-45-and-memory-driven-price-rises/
17. Amazon Web Services, EC2 On-Demand instance pricing — t4g.nano Linux list rate USD 0.0042/hour in us-east-1: https://aws.amazon.com/ec2/pricing/on-demand/
