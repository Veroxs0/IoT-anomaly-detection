# edge/esp32/: ESP32 sketches and collector

**Team decision (12 Dec): the ESP32 is not flashed**; the edge evidence is the *simulated* `esp32_like` profile. These files are for use if the team changes its mind. **They have never been compiled with the real ESP32 toolchain or run on a board.** Only a PC test with a stand-in for the Arduino functions was done, and regenerating the sketches from `c_export/` here gives identical files.

To use: Arduino IDE 2.x, board "ESP32 Dev Module", open one sketch folder (the folder name must equal the `.ino` name, and its three files stay together), upload, Serial Monitor at 115200 baud shows `BEGIN, META, ROW, DONE`. Close the Serial Monitor, then run `python edge/esp32/esp32_collect.py --port COM5 --label "ESP32-WROOM, USB powered"`. Start with the small no-IAT sketch. Failures: "Failed to connect" means hold BOOT while uploading; no port means install the CP210x or CH340 driver; garbage text means the baud rate is not 115200.

| File | What it is and how it works | Output, and where it goes |
|---|---|---|
| `ids_small_50x31_noIAT/` | Sketch folder, 250 test flows, small no-IAT model. Contains `ids_small_50x31_noIAT.ino` (the test loop: scores every embedded flow, compares with the scikit-learn score, times it with the CPU cycle counter), `ids_model.h` (the model, same code as `c_export/`), `test_rows.h` (the flows and reference scores). | Serial text at 115200 baud. |
| `ids_full_200x63/` | Sketch folder, 300 test flows, full 200×63 model (about 230 KB of the 1.2 MB app slot). Same three-file layout. | Serial text. |
| `ids_tiny_25x15/` | Sketch folder, 300 test flows, tiny model. Same layout. | Serial text. |
| `make_esp32_sketches.py` | Generates the three sketch folders from `edge/c_export/` and `data/edge_testset/`. Already run; re-run only if those change. | Overwrites the three sketch folders. |
| `esp32_collect.py` | Reads the serial port (`--port`) or a saved log (`--file log.txt`), checks the scores against scikit-learn, and prints the **measured** time per flow and cycles per tree node (compare with the assumed 60 to 150). | `esp32_rows.csv`, `esp32_summary.json`, `test_manifest.json` in `results/edge/esp32_out/` (default; change with `--out`). |
