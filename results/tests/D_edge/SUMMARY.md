# Test D: edge size and speed (server, one thread)

Run on a server core limited to one thread (Intel Xeon 2.1 GHz). **Not a Raspberry Pi.** Frozen models: LR 4 KB, RF 16 MB, IF 6 MB, AE 0.09 MB, HGB 1.49 MB uncompressed (0.62 MB compressed), 1.6 ms per flow, about 56,000 flows/s in batches of 1,000. A model 6× smaller keeps about 98% of the recall (25 trees × 15 leaves: 0.866). The HGB exported to C: 25,000 nodes, about 225 KB flash, same alerts as scikit-learn.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `test_manifest.json` | Pass or fail of every check, run time, machine information. **Open first.** | Source of the check counts above. |
| `d_size_speed_accuracy_table.csv` | Per model and HGB variant (10 to 200 trees, with and without IAT): size, memory while loading, recall, false-alarm rate, ms per flow, flows per second, threshold, fit time. | The size-against-recall evidence. |
| `d_size_speed_accuracy.png` | Figure of the table. | Report figure. |
| `d_c_export_parity_and_esp32_fit.csv` | Per exported model: trees, nodes, flash bytes, rows tested, max score difference against scikit-learn, alert agreement, average nodes visited per flow. | Proof the C model equals scikit-learn; the ESP32 flash fit. |
| `d_pi_class_scaling_scenarios_ASSUMPTION.csv` | Estimated time per flow if the device were 3×, 6× or 10× slower. **The factors are assumptions, not measurements.** | Label as an assumption wherever quoted. |
| `c_export/` | The first version of the three C models and a tiny harness (`harness.c`: reads flows from a binary file and prints the raw score of each). | Superseded by `edge/c_export/` (same models; Arduino-compatible finite test). |
