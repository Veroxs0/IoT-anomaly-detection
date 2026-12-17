# results/edge/latest/: most recent edge run

The run the dashboard reads. Overwritten on every run. Written by `edge/edge_sim.py`.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `test_manifest.json` | Pass or fail of every check, run time, machine information. **Open first.** | Source of the check counts above. |
| `edge_sim_results.csv` | One row per run (columns explained in `results/edge/SUMMARY.md`). | Read by `dashboard/dashboard_server.py`. |
| `edge_sim_summary.md` | Paste-ready tables: ESP32 static fit and one row per run. | For the report. |
| `edge_sim_summary.png` | Quick figure of the runs. | For the report. |
| `esp32_static_fit.csv` | Flash and RAM of each exported model against the ESP32 budget (1.2 MB app slot, 300 KB RAM): full 225,662 B flash, small 27,806 B, tiny 6,837 B, about 0.4 KB RAM, all fit. | Quote for the ESP32 fit (measured on the host compiler; the Xtensa code size differs a little). |
