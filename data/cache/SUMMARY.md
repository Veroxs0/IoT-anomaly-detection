# data/cache/: the four cached samples

Parquet files made once by notebook `notebooks/tests/P7_V16_A2_data_cache.ipynb` (about 47 minutes in Colab). Each has 46 feature columns plus `raw_label`, `attack_family`, `is_attack`. Test A2 proved that all 10 models score these samples exactly like the original V13 run (difference 0.0). Read them with `pandas.read_parquet(...)` (needs `pyarrow`).

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `train_pool.parquet` | 50,693 rows sampled from the TRAIN partition (Mirai excluded). Used to fit models in Tests C and D. | Read by notebooks C and D. |
| `train_balanced.parquet` | 50,693 rows: the "rebalanced" training set. Same size as the pool because the attack quota could not be filled, so rebalancing resamples nothing. | Read by notebooks C and D. |
| `test_calibration.parquet` | 33,643 rows from the TEST partition. Used only to set thresholds at 1% benign false-alarm rate. | Read by notebooks B, C, D. |
| `validation_primary.parquet` | 26,482 rows from the VALIDATION partition (the primary part, not the sealed reserve): 10,390 benign, 7,233 DDoS, 2,700 DoS, 2,410 Recon, 2,025 Mirai, 1,350 Spoofing, 252 Web-based, 122 BruteForce. Blind evaluation only. | Read by notebooks B, C, D, the dashboard build, and `edge/tools/build_testset.py`. |
