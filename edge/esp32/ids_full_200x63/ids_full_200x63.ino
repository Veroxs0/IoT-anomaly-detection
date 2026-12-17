/* ESP32 IDS benchmark: hgb_selected_200x63_all46
 * Runs the exported HistGradientBoosting intrusion-detection model on 300 flow records stored in flash, compares every score with the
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
  Serial.printf("META,model,hgb_selected_200x63_all46\n");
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
