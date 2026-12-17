# Windows self-test (15 Dec)

Self-test on the team laptop: limiter checks and C parity.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `test_manifest.json` | Pass or fail of every check, run time, machine information. **Open first.** | Source of the check counts above. |
| `raw/c_selftest_*.csv` | Per-flow output of each C parity run (3,000 rows each): `row, raw_score, service_ns, latency_ns, nodes_visited`. Five files: full model clean and 5% missing, tiny model clean and 5% missing, small no-IAT clean. | Evidence for the 100% alert agreement with scikit-learn. |
