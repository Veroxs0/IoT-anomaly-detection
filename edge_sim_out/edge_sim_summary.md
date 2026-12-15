# Edge simulation summary

Machine: Intel64 Family 6 Model 126 Stepping 5, GenuineIntel | 8 logical CPUs | 23.8 GB RAM | Windows-11-10.0.26300-SP0

All numbers below were measured on this machine under the stated limits, EXCEPT rows marked *emulated*: those multiply measured CPU time by an ASSUMED slowdown (Pi) or use the cycles-per-node model (ESP32). Feature extraction from packets is not included.

## ESP32 static fit (from the compiled C object)

| model | flash_bytes_measured_or_formula | flash_bytes_formula | ram_static_plus_stack_bytes | stack_bytes | flash_pct_of_1.2MB_partition | ram_pct_of_300KB_budget | fits_esp32 |
|---|---|---|---|---|---|---|---|
| hgb_selected_200x63_all46 | 225662 | 225662 | 404 | 404 | 18.8 | 0.13 | True |
| hgb_small_50x31_noIAT | 27806 | 27806 | 396 | 396 | 2.3 | 0.13 | True |
| hgb_tiny_25x15_all46 | 6837 | 6837 | 404 | 404 | 0.6 | 0.13 | True |

## Results (one row per run)

| profile | engine | model | mode | status | peak_rss_mb | emulated_device_ms_per_flow | latency_ms_p99 | capacity_flows_s | utilization_at_rate | keeps_up | stream_attack_recall | stream_benign_fpr |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| laptop_full | c | hgb_selected_200x63_all46 | per-flow@500/s | ok | 5.4 | 0.0202 | 0.0914 | 4.946e+04 | 0 | True | 0.9504 | 0.0101 |
| laptop_full | c | hgb_small_50x31_noIAT | per-flow@500/s | ok | 5.2 | 0.0045 | 0.0265 | 2.232e+05 | 0 | True | 0.8942 | 0.0076 |
| laptop_full | c | hgb_tiny_25x15_all46 | per-flow@500/s | ok | 5.2 | 0.0017 | 0.0089 | 5.979e+05 | 0 | True | 0.9306 | 0.0076 |
