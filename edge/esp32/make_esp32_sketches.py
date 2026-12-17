"""Generates the three Arduino sketches (one per exported model). Already run - the folders next to this file are its output.
Re-run only if the C files or the test set change:   python make_esp32_sketches.py"""
import json, re
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; TS = ROOT.parent / 'data' / 'edge_testset'
info = json.loads((TS / 'testset_info.json').read_text()); ref = pd.read_csv(TS / 'ref_scores.csv'); meta = pd.read_csv(TS / 'rows_meta.csv')
N_CLEAN, N_NAN = 250, 50
SHORT = {'hgb_selected_200x63_all46': 'ids_full_200x63', 'hgb_small_50x31_noIAT': 'ids_small_50x31_noIAT', 'hgb_tiny_25x15_all46': 'ids_tiny_25x15'}

def flit(x):
    if np.isnan(x): return 'NAN'
    if np.isinf(x): return 'INFINITY' if x > 0 else '-INFINITY'
    return '%.9gf' % float(x) if ('e' in '%.9g' % float(x) or '.' in '%.9g' % float(x)) else '%.9g.0f' % float(x)

INO = r'''/* ESP32 IDS benchmark: __NAME__
 * Runs the exported HistGradientBoosting intrusion-detection model on __NTEST__ flow records stored in flash, compares every score with the
 * scikit-learn reference, and measures the real time per flow (CPU cycle counter). Results go to the Serial Monitor at 115200 baud.
 * Board: "ESP32 Dev Module" (any ESP32-WROOM-32). Needs the Arduino-ESP32 core 2.x or 3.x. No WiFi, no extra libraries. */
#include <Arduino.h>
#include <math.h>
#include "ids_model.h"
#include "test_rows.h"

static float    raw_out[N_TEST];
static uint32_t cyc_out[N_TEST];
static uint32_t node_out[N_TEST];

static void run_pass(bool record) {
  for (int i = 0; i < N_TEST; i++) {
    unsigned long n0 = ids_visited_nodes();
    uint32_t c0 = ESP.getCycleCount();
    float s = ids_raw_score(TEST_X[i]);
    uint32_t c1 = ESP.getCycleCount();
    if (record) { raw_out[i] = s; cyc_out[i] = c1 - c0; node_out[i] = (uint32_t)(ids_visited_nodes() - n0); }
  }
}

void setup() {
  Serial.begin(115200);
  delay(2500);                       // give the Serial Monitor time to attach
}

void loop() {
  Serial.println("BEGIN");
  Serial.printf("META,model,__NAME__\n");
  Serial.printf("META,n_inputs,%d\nMETA,n_trees,%d\nMETA,n_nodes,%d\nMETA,alert_logit,%.9g\nMETA,n_test,%d\n", N_IN, N_TREES, N_NODES, (double)ALERT_LOGIT, N_TEST);
  Serial.printf("META,chip,%s rev %d\nMETA,cpu_mhz,%u\n", ESP.getChipModel(), (int)ESP.getChipRevision(), (unsigned)ESP.getCpuFreqMHz());
  Serial.printf("META,free_heap_before,%u\nMETA,sketch_size_bytes,%u\nMETA,free_sketch_space_bytes,%u\n", (unsigned)ESP.getFreeHeap(), (unsigned)ESP.getSketchSize(), (unsigned)ESP.getFreeSketchSpace());
  Serial.printf("META,loop_stack_high_water_bytes_before,%u\n", (unsigned)uxTaskGetStackHighWaterMark(NULL));
  run_pass(false);                   // pass 1: warm the flash cache (not recorded)
  uint32_t t0 = micros(); run_pass(true); uint32_t t1 = micros();   // pass 2: recorded
  Serial.printf("META,pass_wall_us,%u\nMETA,loop_stack_high_water_bytes_after,%u\nMETA,min_free_heap,%u\n", (unsigned)(t1 - t0), (unsigned)uxTaskGetStackHighWaterMark(NULL), (unsigned)ESP.getMinFreeHeap());
  for (int i = 0; i < N_TEST; i++)
    Serial.printf("ROW,%d,%.9g,%.9g,%d,%u,%u\n", i, (double)raw_out[i], (double)REF_RAW[i], (int)TEST_Y[i], (unsigned)cyc_out[i], (unsigned)node_out[i]);
  Serial.println("DONE");
  delay(15000);                      // then repeat
}
'''

for model, short in SHORT.items():
    mi = info['c_models'][model]; d = mi['n_in']; src = (ROOT / 'c_export' / f'ids_{model}.c').read_text()
    rows_clean = np.fromfile(TS / mi['rows_file'], dtype=np.float32).reshape(-1, d)[:N_CLEAN]; refs = list(ref[f'ref_raw_{model}'].to_numpy()[:N_CLEAN]); ys = list(meta.is_attack.to_numpy()[:N_CLEAN])
    if d == 46:   # add rows with 5% of cells blanked (NaN) to exercise the missing-value path on the device
        rn = np.fromfile(TS / 'rows_all46_nan5pct.bin', dtype=np.float32).reshape(-1, 46)[N_CLEAN:N_CLEAN + N_NAN]
        rows_clean = np.vstack([rows_clean, rn]); refs += list(ref[f'ref_raw_{model}_nan5pct'].to_numpy()[N_CLEAN:N_CLEAN + N_NAN]); ys += list(meta.is_attack.to_numpy()[N_CLEAN:N_CLEAN + N_NAN])
    n = len(rows_clean); folder = HERE / short; folder.mkdir(exist_ok=True)
    (folder / 'ids_model.h').write_text('#pragma once\n' + src)
    body = [f'// {n} test flows from the V13 PRIMARY validation split ({N_CLEAN} clean' + (f' + {N_NAN} with ~5% of cells set to NaN' if d == 46 else '') + '), with scikit-learn reference scores.',
            '#pragma once', '#include <stdint.h>', '#include <math.h>', f'#define N_TEST {n}', f'static const float TEST_X[N_TEST][N_IN] = {{']
    body += ['  { ' + ', '.join(flit(v) for v in r) + ' },' for r in rows_clean] + ['};']
    body += ['static const float REF_RAW[N_TEST] = { ' + ', '.join('%.9g' % v + 'f' for v in refs) + ' };', 'static const uint8_t TEST_Y[N_TEST] = { ' + ', '.join(str(int(v)) for v in ys) + ' };']
    (folder / 'test_rows.h').write_text('\n'.join(body) + '\n')
    (folder / f'{short}.ino').write_text(INO.replace('__NAME__', model).replace('__NTEST__', str(n)))
    print(short, 'rows', n, 'inputs', d, 'sizes KB:', {p.name: round(p.stat().st_size / 1024) for p in folder.iterdir()})
