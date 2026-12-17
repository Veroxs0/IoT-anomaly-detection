# Edge simulation summary

Machine: Intel(R) Xeon(R) Processor @ 2.30GHz | 2 logical CPUs | 7.8 GB RAM | Linux-6.18.44-fc-v1607-x86_64-with-glibc2.39

All numbers below were measured on this machine under the stated limits, EXCEPT rows marked *emulated*: those multiply measured CPU time by an ASSUMED slowdown (Pi) or use the cycles-per-node model (ESP32). Feature extraction from packets is not included.

## ESP32 static fit (from the compiled C object)

| model | flash_bytes_measured_or_formula | flash_bytes_formula | ram_static_plus_stack_bytes | stack_bytes | flash_pct_of_1.2MB_partition | ram_pct_of_300KB_budget | fits_esp32 |
|---|---|---|---|---|---|---|---|
| hgb_selected_200x63_all46 | 226131 | 225662 | 216 | 208 | 18.8 | 0.07 | True |
| hgb_small_50x31_noIAT | 28298 | 27806 | 200 | 192 | 2.4 | 0.07 | True |
| hgb_tiny_25x15_all46 | 7312 | 6837 | 216 | 208 | 0.6 | 0.07 | True |

## Results (one row per run)

| profile | engine | model | mode | status | peak_rss_mb | emulated_device_ms_per_flow | latency_ms_p99 | capacity_flows_s | utilization_at_rate | keeps_up | stream_attack_recall | stream_benign_fpr |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| laptop_full | c | hgb_selected_200x63_all46 | per-flow@500/s | ok | 2.3 | 0.0079 | 0.0201 | 1.27e+05 | 0 | True | 0.9516 | 0.0128 |
| laptop_full | c | hgb_small_50x31_noIAT | per-flow@500/s | ok | 2.1 | 0.0021 | 0.0059 | 4.792e+05 | 0 | True | 0.8884 | 0.0128 |
| laptop_full | c | hgb_tiny_25x15_all46 | per-flow@500/s | ok | 2.1 | 0.0009 | 0.0027 | 1.093e+06 | 0 | True | 0.9344 | 0.0141 |
| laptop_full | sklearn | Logistic Regression | per-flow | ok | 178.5 | 0.3924 | 0.865 | 2815 | 0.2 | True | 0.8283 | 0 |
| laptop_full | sklearn | Logistic Regression | micro-batch<= 200 | ok | 178.4 | 0.5228 | 1.541 | 2037 | 0.2 | True | 0.8283 | 0 |
| laptop_full | sklearn | Random Forest | per-flow | ok | 215.3 | 15.25 | 1.076e+04 | 50 | 10 | False | 0.9455 | 0.0043 |
| laptop_full | sklearn | Random Forest | micro-batch<= 200 | ok | 216.2 | 1.556 | 42.99 | 490.4 | 1 | False | 0.9455 | 0.0043 |
| laptop_full | sklearn | HistGradientBoosting | per-flow | ok | 186.3 | 3.635 | 22.74 | 587.8 | 0.9 | True | 0.9455 | 0.0086 |
| laptop_full | sklearn | HistGradientBoosting | micro-batch<= 200 | ok | 186.2 | 3.463 | 3.919 | 640.9 | 0.8 | True | 0.9455 | 0.0086 |
| laptop_full | sklearn | Isolation Forest | per-flow | ok | 196.1 | 2.732 | 448.5 | 364.7 | 1.4 | False | 0.7684 | 0.0129 |
| laptop_full | sklearn | Isolation Forest | micro-batch<= 200 | ok | 196.1 | 2.002 | 5.531 | 500.9 | 1 | False | 0.7684 | 0.0129 |
| laptop_full | sklearn | MLP Autoencoder | per-flow | ok | 179.6 | 0.5458 | 1.119 | 2009 | 0.2 | True | 0.5559 | 0.0129 |
| laptop_full | sklearn | MLP Autoencoder | micro-batch<= 200 | ok | 180.9 | 0.4153 | 0.9094 | 2606 | 0.2 | True | 0.5559 | 0.0129 |
| laptop_1thread | c | hgb_selected_200x63_all46 | per-flow@500/s | ok | 2.3 | 0.0138 | 0.0397 | 7.251e+04 | 0 | True | 0.9516 | 0.0128 |
| laptop_1thread | c | hgb_small_50x31_noIAT | per-flow@500/s | ok | 2.1 | 0.002 | 0.005 | 4.9e+05 | 0 | True | 0.8884 | 0.0128 |
| laptop_1thread | c | hgb_tiny_25x15_all46 | per-flow@500/s | ok | 2.1 | 0.0011 | 0.0028 | 8.977e+05 | 0 | True | 0.9344 | 0.0141 |
| laptop_1thread | sklearn | Logistic Regression | per-flow | ok | 179.9 | 0.5431 | 1.221 | 2047 | 0.2 | True | 0.8283 | 0 |
| laptop_1thread | sklearn | Logistic Regression | micro-batch<= 200 | ok | 180 | 0.3786 | 1.054 | 2863 | 0.2 | True | 0.8283 | 0 |
| laptop_1thread | sklearn | Random Forest | per-flow | ok | 214.8 | 2.344 | 208.2 | 427.8 | 1.2 | False | 0.9455 | 0.0043 |
| laptop_1thread | sklearn | Random Forest | micro-batch<= 200 | ok | 214.8 | 1.987 | 6.621 | 501.5 | 1 | False | 0.9455 | 0.0043 |
| laptop_1thread | sklearn | HistGradientBoosting | per-flow | ok | 187.2 | 1.159 | 1.499 | 883 | 0.6 | True | 0.9455 | 0.0086 |
| laptop_1thread | sklearn | HistGradientBoosting | micro-batch<= 200 | ok | 186.2 | 1.275 | 18.16 | 764.1 | 0.7 | True | 0.9455 | 0.0086 |
| laptop_1thread | sklearn | Isolation Forest | per-flow | ok | 195.8 | 2.754 | 461.1 | 362 | 1.4 | False | 0.7684 | 0.0129 |
| laptop_1thread | sklearn | Isolation Forest | micro-batch<= 200 | ok | 196 | 2.004 | 7.802 | 500.7 | 1 | False | 0.7684 | 0.0129 |
| laptop_1thread | sklearn | MLP Autoencoder | per-flow | ok | 179.5 | 0.429 | 0.9179 | 2566 | 0.2 | True | 0.5559 | 0.0129 |
| laptop_1thread | sklearn | MLP Autoencoder | micro-batch<= 200 | ok | 179.7 | 0.3754 | 0.6852 | 2906 | 0.2 | True | 0.5559 | 0.0129 |
| pi4_like | c | hgb_selected_200x63_all46 | per-flow@500/s | ok | 2.3 | 0.0237 | 0.0617 | 4.217e+04 | 0 | True | 0.9516 | 0.0128 |
| pi4_like | c | hgb_small_50x31_noIAT | per-flow@500/s | ok | 2.1 | 0.0076 | 0.0175 | 1.317e+05 | 0 | True | 0.8884 | 0.0128 |
| pi4_like | c | hgb_tiny_25x15_all46 | per-flow@500/s | ok | 2.1 | 0.0037 | 0.0081 | 2.694e+05 | 0 | True | 0.9344 | 0.0141 |
| pi4_like | sklearn | Logistic Regression | per-flow | ok | 179.8 | 1.341 | 7.879 | 1445 | 0.3 | True | 0.8283 | 0 |
| pi4_like | sklearn | Logistic Regression | micro-batch<= 200 | ok | 182.8 | 1.226 | 8.726 | 1114 | 0.4 | True | 0.8283 | 0 |
| pi4_like | sklearn | Random Forest | per-flow | ok | 215 | 49.41 | 2.795e+04 | 20.4 | 24.5 | False | 0.9455 | 0.0043 |
| pi4_like | sklearn | Random Forest | micro-batch<= 200 | ok | 220.1 | 2.123 | 120.2 | 469.4 | 1.1 | False | 0.9455 | 0.0043 |
| pi4_like | sklearn | HistGradientBoosting | per-flow | ok | 187.3 | 31.44 | 1.958e+04 | 28.6 | 17.5 | False | 0.9455 | 0.0086 |
| pi4_like | sklearn | HistGradientBoosting | micro-batch<= 200 | ok | 186.2 | 1.942 | 78.63 | 487.7 | 1 | False | 0.9455 | 0.0086 |
| pi4_like | sklearn | Isolation Forest | per-flow | ok | 196.1 | 9.802 | 4222 | 110.6 | 4.5 | False | 0.7684 | 0.0129 |
| pi4_like | sklearn | Isolation Forest | micro-batch<= 200 | ok | 196.3 | 2.09 | 37.06 | 495.5 | 1 | False | 0.7684 | 0.0129 |
| pi4_like | sklearn | MLP Autoencoder | per-flow | ok | 179.7 | 1.386 | 8.06 | 1379 | 0.4 | True | 0.5559 | 0.0129 |
| pi4_like | sklearn | MLP Autoencoder | micro-batch<= 200 | ok | 179.5 | 0.9679 | 8.057 | 1673 | 0.3 | True | 0.5559 | 0.0129 |
| pi3_like | c | hgb_selected_200x63_all46 | per-flow@500/s | ok | 2.3 | 0.0487 | 0.1329 | 2.053e+04 | 0 | True | 0.9516 | 0.0128 |
| pi3_like | c | hgb_small_50x31_noIAT | per-flow@500/s | ok | 2.1 | 0.0146 | 0.0428 | 6.855e+04 | 0 | True | 0.8884 | 0.0128 |
| pi3_like | c | hgb_tiny_25x15_all46 | per-flow@500/s | ok | 2.1 | 0.006 | 0.0146 | 1.666e+05 | 0 | True | 0.9344 | 0.0141 |
| pi3_like | sklearn | Logistic Regression | per-flow | ok | 180 | 1.994 | 46.86 | 770.3 | 0.6 | True | 0.8283 | 0 |
| pi3_like | sklearn | Logistic Regression | micro-batch<= 200 | ok | 179.7 | 1.468 | 9.701 | 1562 | 0.3 | True | 0.8283 | 0 |
| pi3_like | sklearn | Random Forest | per-flow | ok | 216.9 | 117.2 | 5.838e+04 | 10 | 50.2 | False | 0.9455 | 0.0043 |
| pi3_like | sklearn | Random Forest | micro-batch<= 200 | ok | 215.5 | 2.913 | 321.3 | 436.8 | 1.1 | False | 0.9455 | 0.0043 |
| pi3_like | sklearn | HistGradientBoosting | per-flow | ok | 187.3 | 65.91 | 4.143e+04 | 14 | 35.8 | False | 0.9455 | 0.0086 |
| pi3_like | sklearn | HistGradientBoosting | micro-batch<= 200 | ok | 187.5 | 2.069 | 197.5 | 466.6 | 1.1 | False | 0.9455 | 0.0086 |
| pi3_like | sklearn | Isolation Forest | per-flow | ok | 196.6 | 23.72 | 1.098e+04 | 49.2 | 10.2 | False | 0.7684 | 0.0129 |
| pi3_like | sklearn | Isolation Forest | micro-batch<= 200 | ok | 197.7 | 2.449 | 41.07 | 494 | 1 | False | 0.7684 | 0.0129 |
| pi3_like | sklearn | MLP Autoencoder | per-flow | ok | 184.6 | 2.715 | 273.3 | 430.1 | 1.2 | False | 0.5559 | 0.0129 |
| pi3_like | sklearn | MLP Autoencoder | micro-batch<= 200 | ok | 179.1 | 1.351 | 10.27 | 1674 | 0.3 | True | 0.5559 | 0.0129 |
| pi_zero2_like | c | hgb_selected_200x63_all46 | per-flow@500/s | ok | 2.3 | 0.0804 | 0.2912 | 1.244e+04 | 0 | True | 0.9516 | 0.0128 |
| pi_zero2_like | c | hgb_small_50x31_noIAT | per-flow@500/s | ok | 2.1 | 0.0213 | 0.0507 | 4.698e+04 | 0 | True | 0.8884 | 0.0128 |
| pi_zero2_like | c | hgb_tiny_25x15_all46 | per-flow@500/s | ok | 2.1 | 0.0126 | 0.0317 | 7.94e+04 | 0 | True | 0.9344 | 0.0141 |
| pi_zero2_like | sklearn | Logistic Regression | per-flow | ok | 179.7 | 3.271 | 331.5 | 392.6 | 1.3 | False | 0.8283 | 0 |
| pi_zero2_like | sklearn | Logistic Regression | micro-batch<= 200 | ok | 183.6 | 1.528 | 14.46 | 1885 | 0.3 | True | 0.8283 | 0 |
| pi_zero2_like | sklearn | Random Forest | per-flow | ok | 217.1 | 214.8 | 9.421e+04 | 6.3 | 79.9 | False | 0.9455 | 0.0043 |
| pi_zero2_like | sklearn | Random Forest | micro-batch<= 200 | ok | 216 | 3.433 | 364.4 | 395.8 | 1.3 | False | 0.9455 | 0.0043 |
| pi_zero2_like | sklearn | HistGradientBoosting | per-flow | ok | 190.7 | 118 | 7.194e+04 | 8.1 | 61.4 | False | 0.9455 | 0.0086 |
| pi_zero2_like | sklearn | HistGradientBoosting | micro-batch<= 200 | ok | 187.7 | 2.428 | 316.9 | 431.3 | 1.2 | False | 0.9455 | 0.0086 |
| pi_zero2_like | sklearn | Isolation Forest | per-flow | ok | 198.3 | 39.28 | 1.69e+04 | 33 | 15.1 | False | 0.7684 | 0.0129 |
| pi_zero2_like | sklearn | Isolation Forest | micro-batch<= 200 | ok | 201.1 | 2.609 | 78.98 | 481.9 | 1 | False | 0.7684 | 0.0129 |
| pi_zero2_like | sklearn | MLP Autoencoder | per-flow | ok | 180.7 | 4.006 | 532.9 | 354 | 1.4 | False | 0.5559 | 0.0129 |
| pi_zero2_like | sklearn | MLP Autoencoder | micro-batch<= 200 | ok | 181.7 | 1.815 | 18.14 | 1342 | 0.4 | True | 0.5559 | 0.0129 |
| esp32_like | c | hgb_selected_200x63_all46 | per-flow@500/s | ok | 2.3 | 0.5019 | 0.8929 | 1993 | 0.3 | True | 0.9516 | 0.0128 |
| esp32_like | c | hgb_small_50x31_noIAT | per-flow@500/s | ok | 2.1 | 0.1203 | 0.1833 | 8314 | 0.1 | True | 0.8884 | 0.0128 |
| esp32_like | c | hgb_tiny_25x15_all46 | per-flow@500/s | ok | 2.1 | 0.0443 | 0.0792 | 2.255e+04 | 0 | True | 0.9344 | 0.0141 |
