# data/: data files

Two kinds of data. Neither is the raw CIC-IoT-2023 dataset: that is streamed from Hugging Face (`lacg030175/CIC-IoT-2023-neto-full`, config `random_3way`, revision `bc3fc53b0537cf558f404cf379434b925d14233a`).

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `cache/` | The four exact samples the V13 run used, saved so experiments need no 47-minute re-scan. | See `data/cache/SUMMARY.md`. |
| `edge_testset/` | A fixed 3,000-flow stream for the edge simulator and the ESP32. | See `data/edge_testset/SUMMARY.md`. |

**The sealed reserve is not in this repo.** The 25% reserve of VALIDATION (8,828 rows) was saved separately (Google Drive, `validation_sealed_DO_NOT_SCORE.parquet`) and must not be scored until the team decides what counts as "unseen data".
