# edge/tools/: developer tool

Not needed for normal use.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `build_testset.py` | Built `data/edge_testset/`. `python edge/tools/build_testset.py V13_DIR CACHE_DIR OUT_DIR C_EXPORT_DIR`. Samples 3,000 flows (seed 42) from `validation_primary.parquet`, makes the 5%-missing and no-IAT versions, scores them with the frozen models and the three C-exported models, and records the reference scores. Needs scikit-learn 1.6.1. | The files in `data/edge_testset/`. Already run; re-run only if the model set changes. |
