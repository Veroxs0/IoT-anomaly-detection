# results/: everything the models, tests and simulator produced

Outputs only; nothing here is code. In every test or run folder, **open `test_manifest.json` first**: `overall_pass: true` means every required check passed. Numbers to quote are in the CSVs; keep their labels (measured, assumed, estimated).

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `v13/` | The frozen V13 run: tables, audits, report. | See `results/v13/SUMMARY.md`. |
| `tests/` | Tests A, A2, B, C, D (116 checks, all passed). | See `results/tests/SUMMARY.md`. |
| `edge/` | Edge-simulator runs (cloud VM, Windows laptop). | See `results/edge/SUMMARY.md`. |
| `per_ip/` | Per-IP alert outputs with SIMULATED IPs (12 Dec run, 10/10 checks). | See `results/per_ip/SUMMARY.md`. |
| `dashboard/` | CSV/JSON files the dashboard threshold panels read. | See `results/dashboard/SUMMARY.md`. |
