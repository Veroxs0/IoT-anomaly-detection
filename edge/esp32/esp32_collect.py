#!/usr/bin/env python3
"""Collect and check the ESP32 benchmark output.
  python esp32_collect.py --port COM5            (Windows)      python esp32_collect.py --port /dev/ttyUSB0   (Linux)    python esp32_collect.py --port /dev/cu.usbserial-0001 (Mac)
  python esp32_collect.py --file serial_log.txt   (if you copied the Serial Monitor text into a file instead)
Needs: pip install pyserial  (only for --port).  Close the Arduino Serial Monitor first (only one program can hold the port).
Writes into --out (default esp32_out/): esp32_rows.csv, esp32_summary.json, test_manifest.json and prints a plain-language summary."""
import argparse, json, time, sys
from pathlib import Path
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument('--port'); ap.add_argument('--file'); ap.add_argument('--baud', type=int, default=115200)
ap.add_argument('--out', default=str(__import__('pathlib').Path(__file__).resolve().parents[2] / 'results' / 'edge' / 'esp32_out')); ap.add_argument('--label', default='', help='free text, e.g. "ESP32-WROOM, USB powered"'); ap.add_argument('--timeout', type=int, default=90)
a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

if a.file:
    lines = Path(a.file).read_text(errors='replace').splitlines()
elif a.port:
    import serial
    lines, t0, started = [], time.time(), False
    with serial.Serial(a.port, a.baud, timeout=1) as s:
        s.setDTR(False); s.setRTS(False)
        print(f'Listening on {a.port} ... (press the EN/RESET button on the board if nothing appears within 20 s)')
        while time.time() - t0 < a.timeout:
            ln = s.readline().decode(errors='replace').strip()
            if not ln: continue
            if ln == 'BEGIN': started, lines = True, []          # keep only the first complete block that starts after we attached
            if started: lines.append(ln)
            if ln == 'DONE' and started: break
    (out / 'serial_log.txt').write_text('\n'.join(lines))
else:
    sys.exit('give --port or --file')

meta, rows = {}, []
for ln in lines:
    p = ln.strip().split(',')
    if p[0] == 'META' and len(p) >= 3: meta[p[1]] = ','.join(p[2:])
    elif p[0] == 'ROW' and len(p) == 7: rows.append([float(x) for x in p[1:]])
if 'DONE' not in [l.strip() for l in lines] or not rows: sys.exit('No complete result block found (need BEGIN ... DONE). Check baud rate 115200 and press RESET on the board.')
R = np.array(rows); raw, ref, y, cyc, nodes = R[:, 1], R[:, 2], R[:, 3].astype(int), R[:, 4], R[:, 5]
logit = float(meta['alert_logit']); mhz = float(meta['cpu_mhz']); n = len(R)
alert, ralert = raw >= logit, ref >= logit; ms = cyc / (mhz * 1e3)
nan_rows = slice(250, None) if int(meta['n_inputs']) == 46 else slice(0, 0)
checks = []
def chk(name, ok, detail): checks.append({'name': name, 'passed': bool(ok), 'severity': 'fail', 'detail': detail}); print(('[PASS] ' if ok else '[FAIL] ') + name, detail)
chk('esp32_scores_match_sklearn', np.abs(raw - ref).max() < 1e-4, f'max |ESP32 - sklearn| = {np.abs(raw - ref).max():.2e} on {n} flows')
chk('esp32_alert_decisions_match_sklearn', (alert == ralert).all(), f'{int((alert != ralert).sum())} disagreements of {n}')
if int(meta['n_inputs']) == 46: chk('esp32_missing_value_path_ok', np.abs(raw[250:] - ref[250:]).max() < 1e-4, f"{n - 250} rows with NaN cells")
chk('esp32_cpu_runs_at_240MHz', abs(mhz - 240) < 1, f'{mhz:g} MHz')
chk('esp32_timing_plausible', 0 < np.median(ms) < 50, f'median {np.median(ms):.3f} ms per flow')
fits = int(meta['free_sketch_space_bytes']) > 0
cpn = float(np.sum(cyc) / np.sum(nodes))
summary = {'label': a.label, 'chip': meta.get('chip'), 'cpu_mhz': mhz, 'model': meta['model'], 'n_flows': n, 'n_trees': int(meta['n_trees']), 'n_nodes': int(meta['n_nodes']),
           'ms_per_flow_median': float(np.median(ms)), 'ms_per_flow_mean': float(ms.mean()), 'ms_per_flow_p99': float(np.percentile(ms, 99)), 'ms_per_flow_max': float(ms.max()),
           'flows_per_second_sustained_estimate': float(1e3 / ms.mean()), 'avg_nodes_visited_per_flow': float(nodes.mean()), 'MEASURED_cycles_per_node': cpn,
           'assumed_cycles_per_node_range_used_in_laptop_model': [60, 150], 'cpu_load_at_500_flows_per_s': float(ms.mean() * 500 / 1e3),
           'sketch_size_bytes': int(meta['sketch_size_bytes']), 'free_sketch_space_bytes': int(meta['free_sketch_space_bytes']), 'free_heap_before': int(meta['free_heap_before']),
           'min_free_heap': int(meta['min_free_heap']), 'stack_high_water_before': int(meta['loop_stack_high_water_bytes_before']), 'stack_high_water_after': int(meta['loop_stack_high_water_bytes_after']),
           'attack_recall_on_stream': float(alert[y == 1].mean()), 'benign_fpr_on_stream': float(alert[y == 0].mean())}
(out / 'esp32_summary.json').write_text(json.dumps(summary, indent=2))
import csv
with open(out / 'esp32_rows.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['row', 'esp32_raw', 'sklearn_raw', 'is_attack', 'cycles', 'nodes_visited', 'ms']); [w.writerow([int(r[0]), r[1], r[2], int(r[3]), int(r[4]), int(r[5]), c]) for r, c in zip(R, ms)]
(out / 'test_manifest.json').write_text(json.dumps({'test_id': 'D_esp32_hardware', 'finished_at': time.strftime('%Y-%m-%d %H:%M:%S'), 'overall_pass': all(c['passed'] for c in checks), 'n_checks': len(checks),
                                                   'n_failed': sum(not c['passed'] for c in checks), 'checks': checks, 'info': summary}, indent=2))
print(f"\nMODEL {summary['model']} on {summary['chip']} @ {mhz:g} MHz")
print(f"  time per flow: median {summary['ms_per_flow_median']:.3f} ms, mean {summary['ms_per_flow_mean']:.3f} ms, p99 {summary['ms_per_flow_p99']:.3f} ms  ->  about {summary['flows_per_second_sustained_estimate']:.0f} flows/s")
print(f"  MEASURED cost: {cpn:.0f} CPU cycles per tree node (the laptop model assumed 60-150)")
print(f"  at 500 flows/s the CPU would be {100 * summary['cpu_load_at_500_flows_per_s']:.1f}% busy; flash: sketch {summary['sketch_size_bytes'] / 1024:.0f} KB, {summary['free_sketch_space_bytes'] / 1024:.0f} KB free in the app slot; free heap {summary['min_free_heap'] / 1024:.0f} KB")
print('  all checks passed' if all(c['passed'] for c in checks) else '  SOME CHECKS FAILED - see above')
