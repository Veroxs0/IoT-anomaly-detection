# SHAP case explanations (HistGradientBoosting, attack-probability space)
Base value (average benign reference): 0.0422; decision threshold 0.6610.

## FP_highest_score
Row 20308: BenignTraffic (Benign), actual BENIGN, predicted ATTACK, p=0.9985.
- Pushed toward ATTACK: `IAT`=0.0001369 (+0.344); `rst_count`=0 (+0.249); `urg_count`=0 (+0.099)
- Pushed toward BENIGN: `syn_count`=0 (-0.011); `Tot sum`=7656 (-0.003); `fin_count`=0 (-0.000)

## FP_typical_score
Row 15305: BenignTraffic (Benign), actual BENIGN, predicted ATTACK, p=0.8201.
- Pushed toward ATTACK: `flow_duration`=256.2 (+0.369); `IAT`=0.03425 (+0.340); `rst_count`=525 (+0.052)
- Pushed toward BENIGN: `Rate`=3.362 (-0.055); `Protocol Type`=10.9 (-0.015); `syn_count`=0.1 (-0.010)

## FN_lowest_score
Row 12077: Recon-PortScan (Recon), actual ATTACK, predicted BENIGN, p=0.0031.
- Pushed toward ATTACK: `IAT`=0.001407 (+0.004); `syn_count`=2 (+0.004); `Rate`=48.5 (+0.001)
- Pushed toward BENIGN: `rst_count`=3708 (-0.035); `urg_count`=166.7 (-0.009); `HTTP`=0 (-0.002)

## FN_most_missed_family_Recon_closest_to_threshold
Row 7201: Recon-OSScan (Recon), actual ATTACK, predicted BENIGN, p=0.6592.
- Pushed toward ATTACK: `IAT`=0.05121 (+0.356); `flow_duration`=415.8 (+0.326); `rst_count`=119.8 (+0.108)
- Pushed toward BENIGN: `Rate`=0.3984 (-0.048); `Header_Length`=2.218e+04 (-0.025); `Covariance`=3963 (-0.023)

## TP_near_threshold
Row 10449: DNS_Spoofing (Spoofing), actual ATTACK, predicted ATTACK, p=0.6610.
- Pushed toward ATTACK: `IAT`=0.00148 (+0.303); `Rate`=176.9 (+0.150); `urg_count`=438.3 (+0.089)
- Pushed toward BENIGN: `rst_count`=902 (-0.044); `Tot size`=922.8 (-0.012); `Covariance`=8.946e+05 (-0.007)

## TN_near_threshold
Row 8961: BenignTraffic (Benign), actual BENIGN, predicted BENIGN, p=0.6587.
- Pushed toward ATTACK: `IAT`=0.01705 (+0.283); `rst_count`=8.1 (+0.261); `Rate`=236.1 (+0.102)
- Pushed toward BENIGN: `Header_Length`=2330 (-0.076); `syn_count`=0 (-0.022); `Protocol Type`=13.7 (-0.012)

## Mirai_TP_highest_score
Row 14452: Mirai-greeth_flood (Mirai), actual ATTACK, predicted ATTACK, p=0.9999.
- Pushed toward ATTACK: `IAT`=8.369e+07 (+0.536); `Header_Length`=0 (+0.121); `rst_count`=0 (+0.106)
- Pushed toward BENIGN: `Protocol Type`=47 (-0.018); `syn_count`=0 (-0.004); `Rate`=0.1592 (-0.001)
