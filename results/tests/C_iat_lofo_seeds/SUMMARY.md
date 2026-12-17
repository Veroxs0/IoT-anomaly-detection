# Test C: IAT ablation, unseen families, seeds

Refits 5 models with and without IAT, hides each attack family in turn (leave-one-family-out, LOFO) and repeats with 5 seeds. **Findings:** no-IAT HGB recall 0.905 to 0.822 but noise false alarms 50.7% to 3.8%. Unseen-family detection (HGB all-46, no-IAT): Recon 0.64/0.52, Spoofing 0.58/0.15, BruteForce 0.25/0.36, Web-based 0.76/0.47, DDoS and DoS about 1.00 (only because a sibling flood family stays in training). LR and HGB are deterministic; the autoencoder is unreliable (std 0.05 to 0.11). **The no-IAT model is a post-hoc variant**; by protocol the selected model is the 46-feature HGB.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `test_manifest.json` | Pass or fail of every check, run time, machine information. **Open first.** | Source of the check counts above. |
| `c1_ablation_summary.csv` | Per model and feature set (all 46, no IAT): recall, false-alarm rate, AP, threshold (recalibrated on TEST). | Quote for the IAT trade-off. |
| `c1_detection_by_family.csv` | Detection rate per family for each model and feature set. | Detail. |
| `c1_noise_with_and_without_iat.csv` | False-alarm rate under noise with and without IAT. | Quote for the robustness gain. |
| `c2_lofo_results.csv` | Leave-one-family-out: detection of the hidden family, false-alarm rate, AP, rows used, detection when the family was in training, and the drop. | **The numbers for the "unseen attack" claim** (use Recon, Spoofing second; BruteForce and Web-based are too small). |
| `c3_seed_runs.csv` | Every seed run (5 seeds). | Detail. |
| `c3_seed_summary.csv` | Mean and standard deviation over seeds per model. | Stability evidence. |
| `c_ablation_noise_lofo.png` | One summary figure of the three studies. | Report and demo figure. |
