# results/tests/: Tests A, A2, B, C, D

Each subfolder is the output of the notebook of the same name in `notebooks/tests/`. Checks passed: 37 + 30 + 30 + 10 + 9 = **116**, 0 failed.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `A_smoke/` | Test A, 37 checks, 5.7 min (Colab). | See its `SUMMARY.md`. |
| `A2_cache/` | Test A2, 30 checks, 46.6 min (Colab). | See its `SUMMARY.md`. |
| `B_shap_robustness/` | Test B, 30 checks. SHAP, noise, evasion. | See its `SUMMARY.md`. |
| `C_iat_lofo_seeds/` | Test C, 10 checks. IAT ablation, unseen families, seeds. | See its `SUMMARY.md`. |
| `D_edge/` | Test D, 9 checks. Edge size and speed on one server thread. | See its `SUMMARY.md`. |
