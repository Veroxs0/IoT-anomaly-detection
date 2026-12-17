# Test A2: data cache

Re-streamed the dataset once, saved the samples (now in `data/cache/`) and proved they reproduce V13.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `test_manifest.json` | Pass or fail of every check, run time, machine information. **Open first.** | Source of the check counts above. |
| `cache_family_counts.csv` | Rows per attack family in each sample (train pool, train balanced, test, validation). | Compared with the V13 counts. |
| `cache_reproduction_vs_v13.csv` | For each of the 10 models: macro recall and benign false-alarm rate now against V13. **Difference 0.0 for all 10.** | The proof that the cache equals the V13 samples. |
