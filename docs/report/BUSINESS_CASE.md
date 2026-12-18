# CET433 Project 7 — Business case (sourced costs only)

**Companion to:** `docs/report/REPORT.md`
**Scope:** cost inputs, measured alert volumes and the business metric required by the course brief. This file deliberately contains **no invented costs, dates or alert volumes**.

> **Evidence rule.** Every money figure below has a named publisher and a URL. Every alert count has a named repository file. Derived figures are labelled as arithmetic. Anything that cannot be sourced is placed in the Assumptions register (Section 6) and is left as a named variable rather than a number. The illustrative "false positive = 1, false negative = 10" figures in the V13 notebook and the unsourced cost box removed from dashboard version 2 are **not** used.

---

## 1. Sourced unit costs

| Input | Sourced value | Publisher / source | Date basis | Notes |
|---|---|---|---|---|
| Cost of a data breach (global benchmark) | **USD 4,990,000** average; reported as a 12% increase on the previous year | IBM, *Cost of a Data Breach Report 2026* (https://www.ibm.com/reports/data-breach) | 2026 report | Global benchmark across the studied breached organisations; **not** a forecast for an SME and not the cost of a missed attack for this project. |
| Information security analyst pay | **USD 129,180 per year**; **USD 62.11 per hour** (median) | U.S. Bureau of Labor Statistics, Occupational Outlook Handbook, Information Security Analysts (https://www.bls.gov/ooh/computer-and-information-technology/information-security-analysts.htm) | May 2025 wage data; page last modified 30 Nov 2026 | U.S. national median. Excludes benefits and employer overhead. Lowest 10% below USD 75,090; highest 10% above USD 199,850. |
| Raspberry Pi 5, 1 GB | **USD 45** (current list price) | Raspberry Pi news notice, 1 Dec 2025 (https://www.raspberrypi.com/news/1gb-raspberry-pi-5-now-available-at-45-and-memory-driven-price-rises/) | 1 Dec 2025 | Newly introduced model; no previous price in the notice. |
| Raspberry Pi 5, 2 GB | **USD 55** (current list price; previously USD 50) | Same Raspberry Pi notice | 1 Dec 2025 | One-off hardware price, not a rental. |
| Raspberry Pi 5, 4 GB | **USD 70** (current list price; previously USD 60) | Same Raspberry Pi notice | 1 Dec 2025 | Closest retail analogue to the modelled "Pi class" device. |
| Raspberry Pi 5, 8 GB | **USD 95** (current list price; previously USD 80) | Same Raspberry Pi notice | 1 Dec 2025 | — |
| Raspberry Pi 5, 16 GB | **USD 145** (current list price; previously USD 120) | Same Raspberry Pi notice | 1 Dec 2025 | — |
| Small cloud VM, AWS EC2 `t4g.nano` | **USD 0.0042 per hour**, on-demand, Linux, us-east-1 | Amazon Web Services, EC2 On-Demand pricing (https://aws.amazon.com/ec2/pricing/on-demand/) | Published on-demand list rate | Excludes EBS storage, data transfer and tax. The AWS page renders prices dynamically; confirm the live rate in the AWS Pricing Calculator before submission. |
| Dataset licence cost | CIC-IoT-2023 mirror `lacg030175/CIC-IoT-2023-neto-full` is published under **CC BY 4.0** | Hugging Face dataset card (https://huggingface.co/datasets/lacg030175/CIC-IoT-2023-neto-full); original publisher UNB/CIC (https://www.unb.ca/cic/datasets/iotdataset-2023.html) | Pinned run revision `bc3fc53b0537cf558f404cf379434b925d14233a` | No licence fee is stated by the source. No monetary value is inserted here. |

## 2. Derived unit costs (arithmetic only)

The following are calculations from the sourced inputs above, not new claims:

- **Small cloud VM:** USD 0.0042/hour × 8,760 hours/year = **USD 36.79 per VM-year** (list compute only; 8,760 is the number of hours in a non-leap year).
- **Hardware versus one year of cloud compute:** a Pi 5 4 GB at USD 70 costs about 1.9× one VM-year at USD 36.79. This ratio is arithmetic from the two sourced prices and ignores power, cooling, storage and support.
- **Scale of the IBM benchmark** (context only, not a predicted loss):
  - USD 4,990,000 ÷ USD 62.11/hour ≈ **80,341 analyst-hours** at the BLS median rate.
  - USD 4,990,000 ÷ USD 36.79/VM-year ≈ **135,627 VM-years** at the AWS list rate.
  - USD 4,990,000 ÷ USD 70 ≈ **71,286 Pi 5 4 GB units** at the current Raspberry Pi list price.
  These divisions show the magnitude of the global benchmark; they do **not** estimate this project's expected loss, because no SME-specific breach probability or loss figure was sourced.

## 3. Measured volumes used in the business metric

| Volume | Value | Source |
|---|---|---|
| Flows in the scored primary VALIDATION sample | 26,482 (10,390 benign; 16,092 attack) | `results/dashboard/dashboard_meta.json` |
| Alerts at the selected threshold 0.6609733700752258 | 15,415 | `results/dashboard/dashboard_meta.json`; `results/dashboard/threshold_sweep.csv` |
| False alerts in that sample | 103 | `results/dashboard/dashboard_meta.json` |
| Missed attack flows in that sample | 780 | `results/dashboard/dashboard_meta.json` |
| Correctly detected attack flows in that sample | 15,312 | `results/dashboard/dashboard_meta.json` |
| Benign false-alarm rate | 0.991% | `results/dashboard/dashboard_meta.json` |

These counts come from the frozen HGB scoring the sample once, with the sealed reserve excluded. **Not used for costing:** the per-IP demo stream (49,645 flows, 43,379 alerts, 8 false alerts, `results/per_ip/run_manifest.json`) is excluded because its IPs are generated, its detector is a separate benign envelope rather than HGB, and the file itself says the counts are meaningful about a real network only if `ips_are_simulated` is false.

## 4. Business metric: analyst triage hours

The brief asks for one business metric with stated assumptions. The metric is **analyst triage hours and their wage value**, kept as a formula because the time input is unsourced.

Let **t** = minutes an analyst spends reviewing one alert. The team must obtain **t** from the customer; no value is assumed in this document.

From the measured sample in Section 3 (arithmetic):

| Quantity | Formula | Value in terms of t |
|---|---|---|
| Hours to review all alerts in the 26,482-flow sample | 15,415 × t ÷ 60 | **256.9 × t hours** |
| Wage cost of reviewing all alerts | (15,415 × t ÷ 60) × 62.11 | **USD 15,957 × t** (approx.) |
| Hours spent on false alerts only | 103 × t ÷ 60 | **1.72 × t hours** |
| Wage cost of false alerts only | (103 × t ÷ 60) × 62.11 | **USD 106.6 × t** (approx.) |

For example, if the customer supplies a value for **t**, the last row is the avoidable review cost in that sample. No breach-loss saving is claimed: that would require an SME-specific attack probability and loss, neither of which was sourced.

## 5. Deployment cost discussion

The only sourced recurring unit cost is the small VM at USD 36.79 per VM-year (compute only). The only sourced hardware costs are the Raspberry Pi 5 list prices in Section 1. A deployment estimate therefore needs the unsourced inputs in Section 6 (number of devices, hours of operation, storage and egress). What can be said from evidence is limited to:

- The chosen model's C export needs **225,662 bytes of flash and 404 bytes of RAM** for inference and fits the ESP32 default app partition (`results/tests/D_edge/d_c_export_parity_and_esp32_fit.csv`). A small device is plausible on memory grounds.
- The measured C model takes about 0.001–0.02 ms per flow on the team laptop; Raspberry Pi and ESP32 timings are **assumed** slowdowns and a **cycle-model estimate** respectively, not measurements. They cannot be used to size hardware until real device tests exist.
- Packet-to-feature extraction is not timed, so any end-to-end cost per flow is incomplete.

## 6. Assumptions register — unsourced, to be supplied or decided

None of the following has a sourced value in this repository or in the public pages cited. They are listed so the SME can fill them in; they are **not** used as numbers above.

1. **t — minutes per alert triage.** Needed to turn Section 4's formula into a cost.
2. **Production flow rate** and hours of operation. The repo's "keeps up" test uses an *assumed* 500 flows/s; that is a test setting, not a measured SME rate.
3. **Number of monitored devices / sites** and the mix of local Pi hardware versus cloud VMs.
4. **Storage, data transfer, power, cooling and support** costs; none are included in the sourced unit prices.
5. **Local wage and overhead** in the customer's country; the BLS figure is a U.S. median.
6. **SME-specific breach probability and loss.** The IBM figure is a global benchmark and must not be multiplied by an invented probability.
7. **Defence date, format and presenter allocation** — TBC by the team; nothing is assumed.
8. **Whether the sealed reserve may be used as the "unseen data" demo** — still undecided in `TIMELINE.md`; no decision is recorded here.
9. **Whether the ESP32 stays unflashed** — the 12 Dec 2026 team decision was not to flash it; any change is a new decision, not a cost assumption.

## 7. Items explicitly excluded from this business case

- The V13 notebook's illustrative **FP = 1, FN = 10** cost inputs.
- Dashboard v2's cost box, which was removed because its inputs were unsourced.
- Per-IP alert counts treated as real-network alerts (they are simulated).
- Raspberry Pi and ESP32 timing estimates presented as measured hardware results.
- Any claim of a deployable product, inference API, or external/time-separated validation.

## 8. References

1. IBM, *Cost of a Data Breach Report 2026*: https://www.ibm.com/reports/data-breach
2. U.S. Bureau of Labor Statistics, *Information Security Analysts*, Occupational Outlook Handbook: https://www.bls.gov/ooh/computer-and-information-technology/information-security-analysts.htm
3. Raspberry Pi, *1GB Raspberry Pi 5 now available at $45, and memory-driven price rises*, 1 Dec 2025: https://www.raspberrypi.com/news/1gb-raspberry-pi-5-now-available-at-45-and-memory-driven-price-rises/
4. Amazon Web Services, *EC2 On-Demand Instance Pricing*: https://aws.amazon.com/ec2/pricing/on-demand/
5. Hugging Face dataset card, `lacg030175/CIC-IoT-2023-neto-full` (CC BY 4.0): https://huggingface.co/datasets/lacg030175/CIC-IoT-2023-neto-full
6. Canadian Institute for Cybersecurity, UNB, *IoT Dataset 2023*: https://www.unb.ca/cic/datasets/iotdataset-2023.html
7. Repository evidence: `results/dashboard/dashboard_meta.json`, `results/dashboard/threshold_sweep.csv`, `results/per_ip/run_manifest.json`, `results/tests/D_edge/d_c_export_parity_and_esp32_fit.csv`, `TIMELINE.md`.
