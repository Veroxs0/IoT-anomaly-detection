# notebooks/tests/: Phase 2 test notebooks (A to D)

Each notebook is a test: it runs, checks itself, and writes `test_manifest.json` (pass or fail per check) plus CSVs into a result folder. **Open `test_manifest.json` first; `overall_pass: true` means the test passed.** Total: 37 + 30 + 30 + 10 + 9 = 116 checks, all passed.

**How to run in Colab:** File, Upload notebook, then Runtime, Run all. If it says "version mismatch", use Runtime, Restart session and run from the setup cell. A notebook asks for the V13 zip (a zip of `models/v13/` plus the V13 tables) and, for B, C and D, for the cache (`data/cache/` zipped as `P7_V16_cache.zip`, or the Drive folder `p7_v16_cache`). Run one notebook at a time per output folder. The results in `results/tests/` came from these runs.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `P7_V16_A_smoke_test.ipynb` | Test A (Colab original, about 6 min). Checks the pinned dataset is reachable, all 10 models load, real rows score correctly, SHAP runs, and reports the Colab hardware. | `results/tests/A_smoke/` (37 checks passed). |
| `P7_V16_A2_data_cache.ipynb` | Test A2 (Colab original, about 47 min, the only slow one). Re-streams the dataset once, saves the four samples, proves they reproduce V13. | The files in `data/cache/` and `results/tests/A2_cache/` (30 checks passed). |
| `P7_V16_B_shap_robustness_EXECUTED.ipynb` | Test B (about 1 min, executed copy with outputs). TreeSHAP on the HGB, noise robustness (4 models × 4 severities × 5 seeds), one-feature-at-a-time noise, evasion test. | `results/tests/B_shap_robustness/` (30 checks passed). |
| `P7_V16_C_iat_lofo_seeds_EXECUTED.ipynb` | Test C (about 1 min, executed copy). Refits 5 models with and without IAT, leave-one-family-out (hide each family), 5 random seeds. | `results/tests/C_iat_lofo_seeds/` (10 checks passed). |
| `P7_V16_D_edge_benchmark_EXECUTED.ipynb` | Test D (about 1 min, executed copy). Size, latency and throughput of the frozen models, smaller HGB variants, export of the HGB to C and its check against scikit-learn, ESP32 flash fit, assumed Pi scaling. | `results/tests/D_edge/` (9 checks passed). |
