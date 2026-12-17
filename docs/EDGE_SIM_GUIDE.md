> **Paths in this guide use the old flat layout.** In the organised repo: `edge_sim.py` is `edge/edge_sim.py`; `esp32/` is `edge/esp32/`; `c_export/` is `edge/c_export/`; `edge_testset/` is `data/edge_testset/`; `v13_models/` is `models/v13/`; `edge_sim_out/` is `results/edge/latest/`; `esp32_out/` is `results/edge/esp32_out/`; `dashboard_pipeline.py` is `dashboard/dashboard_pipeline.py`. Run commands from the project root, for example `python edge/edge_sim.py selftest`. See `docs/REORGANIZATION_MAP.md`.

# P7 Step D on a laptop — edge-device simulator (+ ESP32)

This folder runs the **edge test of Project 7** (the "will it fit and keep up on a small device?" question) on an ordinary laptop, while **holding the program to the budget of a small device**, and gives you the sketches to run the same model on your **ESP32**.

Everything is checked by a test that writes `test_manifest.json` (pass/fail per check) and CSV files, like the earlier tests.

## 1. What is really limited, and what is only modelled (say this in the report)

| Device budget | How it is applied | Real or modelled? |
|---|---|---|
| CPU cores | the model process is pinned to N cores (`psutil.cpu_affinity`) | **real** (Windows, Linux. *Not macOS*: the program warns and skips it) |
| Threads | `OMP/OPENBLAS/MKL_NUM_THREADS`, `threadpoolctl`, sklearn `n_jobs`, never more threads than cores | **real** |
| RAM | a watchdog checks the process' memory every 20 ms and **kills it** when it passes the cap; the run is then reported as `OOM_KILLED_BY_RAM_CAP` | **real**, but a watchdog (a tiny overshoot is possible) and only the whole process counts |
| CPU speed (Python/sklearn models) | duty-cycle throttle: the process is paused/resumed so it only gets 1/slowdown of a core | **real but approximate**. The *slowdown factor itself (3x, 6x, 10x) is an assumption*, same convention as the earlier Pi scaling file |
| CPU speed (C model) | measured time per flow on this laptop × slowdown, fed through a queue model at the arrival rate | **modelled** (a microsecond job cannot be throttled by pausing) |
| ESP32 speed | visited tree nodes × 60 / 105 / 150 CPU cycles per node at 240 MHz | **estimate** until you run the sketch on the board (step 6) |
| ESP32 flash / RAM | from the compiled C object (`size -A`, stack usage) | measured on the host compiler; flash tables are exact, code size differs a little on the Xtensa CPU |

Not included anywhere: extracting the 46 flow features from packets (that is a separate tool, e.g. CICFlowMeter).

**Profiles** (`python edge_sim.py profiles`):

| name | cores | threads | RAM cap | assumed slowdown | meaning |
|---|---|---|---|---|---|
| `laptop_full` | all | all | none | 1x | your laptop as it is (reference) |
| `laptop_1thread` | 1 | 1 | none | 1x | same conditions as the earlier server test → you can compare |
| `pi4_like` | 4 | 4 | 2048 MB | 3x | Raspberry Pi 4 class |
| `pi3_like` | 4 | 4 | 1024 MB | 6x | Raspberry Pi 3 class |
| `pi_zero2_like` | 2 | 2 | 384 MB | 10x | Pi Zero 2 W (512 MB minus OS) |
| `esp32_like` | 1 | 1 | 16 MB process | cycle model | ESP32-WROOM, C model only |

## 2. Install (once)

You need Python 3.10 – 3.13.

```
pip install numpy pandas psutil matplotlib
```

**C compiler** (for the C model that also goes on the ESP32):
- Linux: `sudo apt install build-essential` (usually already there)
- macOS: `xcode-select --install`
- Windows: simplest is `pip install ziglang` (the program finds and uses it automatically)

**Python models (optional but wanted):** the frozen V13 models were saved with **scikit-learn 1.6.1 exactly**:
```
pip install scikit-learn==1.6.1 joblib threadpoolctl
```
Use a fresh virtual environment (`python -m venv p7env`) so this does not disturb other projects. If the version is different, the Python-model part is skipped with a warning and the C part still runs. The five needed model files are already in `v13_models/` (copied unchanged from the V13 outputs).

## 3. Run

### Dashboard workflow (recommended)

Double-click **`Start P7 Dashboard.bat`**. It starts the local dashboard at
`http://127.0.0.1:8080/`, opens it in your browser, runs the quick P7
evaluation, and publishes the new results automatically. The dashboard polls
the local service every 15 seconds and shows the latest model time, p99 latency,
capacity decision, pipeline state, and ESP32 collection state.

For the complete evaluation instead of the quick smoke test, open PowerShell in
this folder and run:

```
.\.p7env\Scripts\python.exe dashboard_pipeline.py full
```

The pipeline uses the stored V13 models. This package does not include the
original V13 training dataset or an independent training script; when that
trainer is added, make it write its model artefacts here before running this
pipeline and the dashboard will pick up the new evaluation output.

On Windows, CPU duty-cycle calibration can vary with the operating-system
scheduler. Such checks are reported as warnings: Pi slowdown figures remain
modelled assumptions, while C compilation, model-parity, RAM, core-pinning,
and completed-run checks remain required checks.

Open a terminal **in this folder**.

```
python edge_sim.py selftest      # ~20 s. Proves on YOUR machine that the limiters work and the C export matches sklearn
python edge_sim.py all           # self-test + all profiles + summary.  ~10-25 min (the slowest profiles are slow on purpose)
python edge_sim.py all --engines c       # only the C model: ~2 min
python edge_sim.py run --profile esp32_like --engines c
python edge_sim.py run --profile custom --cores 2 --threads 2 --ram-mb 256 --slowdown 4
```
`--rate 500` (default) is the *assumed* load of 500 flows per second. Change it to test other loads. Close heavy programs (browser, video) while it runs, otherwise timings get noisy.

## 4. What you get (in `edge_sim_out/`)

| file | content |
|---|---|
| `test_manifest.json` | every check with PASS/FAIL. **Look at this first.** `overall_pass: true` is the goal |
| `edge_sim_summary.md` | ready-to-paste tables: ESP32 fit and one row per run |
| `edge_sim_results.csv` | all numbers (latency percentiles, capacity, utilisation, peak RAM, agreement with sklearn, recall/FPR on the stream) |
| `esp32_static_fit.csv` | flash and RAM of each exported model against the ESP32 budget |
| `edge_sim_summary.png` | quick figure |
| `raw/` | per-flow timings of every run |

Column hints: `emulated_device_ms_per_flow` = time per flow on the simulated device; `capacity_flows_s` = flows per second it could handle; `utilization_at_rate` = share of the CPU busy at the chosen rate; **`keeps_up` = busy < 95 % of the time AND 99th-percentile latency < 1 s**; `status` = `ok` or `OOM_KILLED_BY_RAM_CAP` (an out-of-memory result is a valid finding: "this model does not fit this device").

What the checks prove:
- the C code reproduces scikit-learn (max score difference ~1e-5, identical alert decisions on 3,000 validation rows, also with 5 % missing cells);
- pinning, thread cap, RAM kill and CPU throttle really act on the process (measured, not assumed);
- the 1-thread laptop profile lands close to the earlier server test (a sanity link between the two machines);
- every finished run stayed inside its RAM cap.

## 5. How to read the results honestly

- **Threads can hurt one-flow-at-a-time scoring in Python.** Compare `laptop_full` with `laptop_1thread`: Random Forest with several threads is far slower per flow than with one thread. Micro-batching (rows `micro-batch`) usually helps; use 1 thread for per-flow scoring.
- **The C model is far cheaper than the Python pipeline** for the same HGB model (microseconds vs about a millisecond per flow) and gives the same alerts; that is the argument for tiny devices.
- The Pi slowdowns (3/6/10x) are assumptions. If a teammate has a real Pi, copy this folder to it and run `python edge_sim.py run --profile laptop_full --engines c,sklearn`; those numbers replace the assumption.
- The recall/FPR shown per run come from a **3,000-row random sample** of the PRIMARY validation split (not the sealed reserve) and are only a sanity check; the full-validation numbers are in the earlier tests.

## 6. The ESP32 (real hardware)

Three ready sketches in `esp32/`, one per exported model. **Start with `ids_small_50x31_noIAT`** (smallest compile, quick), then `ids_full_200x63` (the model selected in V13). Each sketch contains 250-300 test flows, scores them on the chip, compares with the scikit-learn score, and times every flow with the CPU cycle counter.

1. Install **Arduino IDE 2.x** and, in *Boards Manager*, install **"esp32 by Espressif Systems"** (2.x or 3.x).
2. Open the sketch: *File → Open →* `esp32/ids_small_50x31_noIAT/ids_small_50x31_noIAT.ino` (the folder name must equal the `.ino` name; keep the three files together).
3. *Tools → Board → ESP32 Arduino → **ESP32 Dev Module***; choose your port. Leave other settings default (the full model needs ~230 KB of the ~1.2 MB app slot).
4. Upload. Open *Serial Monitor* at **115200 baud**. After ~3 s you should see `BEGIN … META … ROW … DONE`.
5. Close the Serial Monitor (it blocks the port), then collect and check:
   ```
   pip install pyserial
   python esp32/esp32_collect.py --port COM5 --label "ESP32-WROOM, USB powered"      # Linux: /dev/ttyUSB0   Mac: /dev/cu.usbserial-XXXX
   ```
   (or copy the Serial Monitor text to `log.txt` and run `python esp32/esp32_collect.py --file log.txt`). Press the board's EN/RESET button if the script waits.
6. Output in `esp32_out/`: `esp32_summary.json`, `esp32_rows.csv`, `test_manifest.json`. The script prints the **measured** time per flow and the **measured cycles per tree node** — compare with the 60-150 assumed in `esp32_like`, and replace the estimate in the report by the measurement.

If something fails: *"Failed to connect"* → hold the BOOT button while uploading; no port → install the CP210x or CH340 USB driver; *"Sketch too big"* → *Tools → Partition Scheme → Huge APP* (only needed if you add WiFi code later); garbage characters → baud must be 115200.

**Status of the ESP32 code:** the sketch logic and the model code were compiled and executed on a PC with a stand-in for the Arduino functions, and the collector was run on that output (scores match sklearn, including the rows with missing cells). They have **not** been compiled with the real ESP32 toolchain or run on a board yet, so a first-upload problem is possible — send the compiler message and it can be fixed.

## 7. Folder map

```
edge_sim.py            the simulator (profiles, limiters, C and Python engines, self-test, summary)
sk_compat.py           classes the V13 pickles need
c_export/              the exported model (3 variants) + the benchmark harness (same model code as the ESP32 build)
edge_testset/          3,000 validation flows (46 / 45 features) + sklearn reference scores + thresholds
v13_models/            the 5 frozen V13 models used by the Python engine (unchanged)
esp32/                 Arduino sketches, generator, serial collector
tools/build_testset.py how edge_testset/ was made (developer use)
example_results/       a complete run of `edge_sim.py all` made on a cloud VM (2 vCPU), for reference only - run it on your own laptop to get your numbers
```

Changes versus the earlier Test D C files: only `isfinite()` was replaced by an equivalent inline helper (needed so the same file compiles under the Arduino C++ toolchain); parity was re-verified.
