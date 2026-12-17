# results/edge/: edge-simulator runs

Three runs from three different machines and depths. **Do not compare their times without naming the machine.** Each run folder has `test_manifest.json` (open first), and runs of `edge_sim.py` also have `edge_sim_results.csv`, `edge_sim_summary.md`, `edge_sim_summary.png`, `esp32_static_fit.csv`. See the table of columns below.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `latest/` | The most recent run, and the one the dashboard reads. Overwritten by every `edge_sim.py` or `dashboard_pipeline.py` run. At delivery it holds the 15 Dec 19:58 run on the team laptop (Windows 11, 8 logical CPUs, 23.8 GB): **quick, C models only, 7 checks passed**, so no Python engine, throttle or parity checks. Copy it elsewhere before re-running if you need it. | Folder `raw/` (per-flow timings) is created on each run and git-ignored. |
| `cloud_vm_full_run_12dec/` | A complete `edge_sim.py all` run on a cloud VM (2 vCPU Xeon 2.3 GHz, 7.8 GB, Linux): **24 checks, all passed**, 10.2 min. Reference for the full set of checks. | Reference only; run it on your own laptop for your numbers. |
| `windows_selftest_15dec/` | Self-test on the team laptop on 15 Dec 19:31: 13 checks, 0 failed, **3 warnings** (the CPU-throttle checks: requested 0.5/0.2/0.1 of a core, achieved 0.015/0.861/0.917). `raw/` has the per-flow outputs of the five C parity runs (3,000 flows each, clean and 5%-missing). The compiled `build/` files were removed. | Evidence that the throttle does not work on Windows. |
| `esp32_out/` | Not present. Created by `edge/esp32/esp32_collect.py` if a board is ever run (the team decided on 12 Dec not to flash it). | n/a |

**Columns of `edge_sim_results.csv` (one row per run):** `profile, engine (c or sklearn), model, mode (per-flow or micro-batch), n_flows, rate_flows_s, status (ok or OOM_KILLED_BY_RAM_CAP), peak_rss_mb, host_cpu_ms_per_flow` (measured here), `emulated_device_ms_per_flow` (measured × assumed slowdown, or the ESP32 cycle model), `latency_ms_p50/p95/p99/max`, `capacity_flows_s`, `utilization_at_rate`, **`keeps_up`** (busy < 95% and p99 < 1 s at the assumed rate), `max_abs_raw_diff_vs_sklearn`, `alert_agreement_vs_sklearn`, `stream_attack_recall`, `stream_benign_fpr` (on 3,000 sampled validation flows, a sanity check only), `speed_basis` (how the device time was obtained).

**Honest labels:** laptop rows are measured; Pi rows use assumed 3×/6×/10× slowdowns; ESP32 rows are a cycle-model estimate (60/105/150 cycles per tree node at 240 MHz); on Windows the Python-engine p99 and `keeps_up` on Pi profiles are not reliable (the throttle fails); packet-to-feature extraction is not included.
