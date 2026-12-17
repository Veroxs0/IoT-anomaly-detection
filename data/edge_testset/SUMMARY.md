# data/edge_testset/: the 3,000-flow edge stream

Built once by `edge/tools/build_testset.py` from `validation_primary.parquet` (never the sealed reserve), seed 42. The laptop simulator and the ESP32 sketches both replay these flows, so their answers can be compared with scikit-learn.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `rows_all46.bin` | 3,000 flows × 46 features, float32, row-major, binary (552,000 bytes). Input of the 200×63 and 25×15 C models. | Read by `edge/edge_sim.py` and the C harness. |
| `rows_all46_nan5pct.bin` | The same flows with 5% of the cells set to NaN, to test missing-value handling. | Read by `edge/edge_sim.py` (parity test with missing cells). |
| `rows_noIAT.bin` | 3,000 flows × 45 features (IAT removed), float32 (540,000 bytes). Input of the no-IAT model. | Read by `edge/edge_sim.py`. |
| `rows_meta.csv` | One line per flow: `row, raw_label, attack_family, is_attack` (ground truth, for evaluation only). | Used to compute recall and false-alarm rate on the stream. |
| `feature_order_all46.csv` | The 46 feature names in column order. | Reference; defines the column order of the `.bin` files. |
| `ref_scores.csv` | scikit-learn reference scores for every flow: raw log-odds of the three exported HGB models (also with 5% missing cells) and scores of the five frozen V13 models. | The simulator compares the C output with these (max difference about 1e-5, same alert decisions). |
| `testset_info.json` | Settings: 3,000 rows, seed 42, NaN fraction 0.05, source file, scikit-learn 1.6.1, thresholds, per-model C settings (alert logit, input count, alert rate, source hash), rows per family. | Read by the simulator and the ESP32 sketch generator. |
