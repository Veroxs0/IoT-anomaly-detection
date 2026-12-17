# edge/: edge-device simulator, C export, ESP32

Answers: **will the model fit and keep up on a small device?** The simulator runs the model on your laptop while limiting cores, threads and RAM, replays 3,000 flows at an assumed 500 flows per second, and reports time per flow, p99 latency and whether the device "keeps up" (busy less than 95% of the time **and** 99th-percentile latency under 1 second).

Run from the project root (use the venv Python):
```
python edge/edge_sim.py profiles            # list the device profiles
python edge/edge_sim.py selftest            # about 20 s: do the limiters and the C export work here?
python edge/edge_sim.py all --engines c     # C model only, about 2 min
python edge/edge_sim.py all                 # everything, about 10 to 25 min
python edge/edge_sim.py run --profile esp32_like --engines c
```
Needs `numpy pandas psutil matplotlib`, a C compiler (`ziglang` on Windows) and, for the Python engine, scikit-learn 1.6.1.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `edge_sim.py` | **The simulator.** Commands `profiles`, `selftest`, `run`, `all`. For each profile (laptop_full, laptop_1thread, pi4_like 3×, pi3_like 6×, pi_zero2_like 10×, esp32_like) it compiles the C models from `c_export/`, runs them on `data/edge_testset/`, and runs the Python models from `models/v13/`. Limits: core pinning (psutil), thread caps (env vars), RAM cap (a watchdog kills the process: `OOM_KILLED_BY_RAM_CAP`), CPU speed (duty-cycle throttle for Python; measured time × assumed slowdown through a queue for C; visited nodes × 60/105/150 cycles at 240 MHz for the ESP32). Pi slowdowns and ESP32 times are **assumptions/estimates**. Options: `--rate`, `--n-c`, `--n-sk`, `--engines c,sklearn`, `--out`, `--cores --threads --ram-mb --slowdown` with `--profile custom`. | Writes to `--out` (default `results/edge/latest/`): `test_manifest.json`, `edge_sim_results.csv`, `edge_sim_summary.md`, `edge_sim_summary.png`, `esp32_static_fit.csv`, `raw/`, `build/` (compiled files, git-ignored). On Windows the three CPU-throttle checks are warnings, because the throttle is unreliable there. |
| `sk_compat.py` | Defines `FiniteValueEncoder` and `signed_log1p`, which the V13 pickles refer to (they were pickled from `__main__` in the V13 notebook). `register_in_main()` copies them into `__main__` so `joblib.load` works. | No output; imported by `edge_sim.py` and `tools/build_testset.py`. |
| `c_export/` | The HGB exported as plain C, plus the benchmark harness. | See `edge/c_export/SUMMARY.md`. |
| `esp32/` | Arduino sketches for a real ESP32 and the serial collector. | See `edge/esp32/SUMMARY.md`. |
| `tools/` | Developer tool that built the test set. | See `edge/tools/SUMMARY.md`. |
