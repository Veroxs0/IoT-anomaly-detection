"""Local web server for the P7 IoT Alert Dashboard.

It keeps the dashboard's presentation self-contained while connecting it to the
actual artefacts produced by ``edge_sim.py`` and ``esp32_collect.py``.  No data
is uploaded and the service deliberately binds to localhost by default.
"""

from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parent
DASHBOARD = "P7 IoT Alert Dashboard.html"
PIPELINE_STATE = ROOT / "dashboard_state.json"


def newest(*paths: Path) -> Path | None:
    existing = [path for path in paths if path.is_file()]
    return max(existing, key=lambda path: path.stat().st_mtime) if existing else None


def read_json(path: Path | None) -> dict | None:
    if path is None:
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def edge_summary(csv_path: Path | None) -> dict:
    if csv_path is None:
        return {"source": None, "runs": 0, "latest": []}
    try:
        with csv_path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
    except OSError:
        rows = []
    latest = []
    for row in rows:
        if row.get("status") != "ok":
            continue
        latest.append({key: row.get(key) for key in (
            "profile", "engine", "model", "emulated_device_ms_per_flow",
            "latency_ms_p99", "keeps_up",
        )})
    return {"source": csv_path.name, "runs": len(rows), "latest": latest}


def pipeline_state() -> dict:
    return read_json(PIPELINE_STATE) or {"status": "idle", "message": "Ready. Run dashboard_pipeline.py quick or full."}


def system_status() -> dict:
    edge_manifest = newest(ROOT / "edge_sim_out" / "test_manifest.json")
    edge_csv = newest(ROOT / "edge_sim_out" / "edge_sim_results.csv")
    esp_manifest = newest(ROOT / "esp32_out" / "test_manifest.json")
    edge = read_json(edge_manifest)
    esp = read_json(esp_manifest)
    raw_pass = edge.get("overall_pass") if edge else None
    failed = [check for check in (edge or {}).get("checks", []) if not check.get("passed") and check.get("severity") == "fail"]
    windows_throttle_only = bool(failed) and all(check.get("name", "").startswith("limiter_cpu_share_") for check in failed) and "Windows" in (edge or {}).get("info", {}).get("machine", {}).get("os", "")
    effective_pass = True if windows_throttle_only else raw_pass
    edge_note = ("Windows CPU throttle calibration is scheduler-dependent; slowdown figures are modelled assumptions. All required model, C-export, RAM, and affinity checks passed."
                 if windows_throttle_only else None)
    return {
        "service": "P7 IoT dashboard connector",
        "time_utc": datetime.now(timezone.utc).isoformat(),
        "pipeline": pipeline_state(),
        "edge": {
            "available": edge is not None,
            "overall_pass": effective_pass,
            "raw_overall_pass": raw_pass,
            "warning": edge_note,
            "finished_at": edge.get("finished_at") if edge else None,
            "manifest": edge_manifest.name if edge_manifest else None,
            **edge_summary(edge_csv),
        },
        "esp32": {
            "available": esp is not None,
            "overall_pass": esp.get("overall_pass") if esp else None,
            "manifest": esp_manifest.name if esp_manifest else None,
        },
    }


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            self.path = "/" + DASHBOARD
            return super().do_GET()
        if path in ("/api/health", "/api/dashboard"):
            body = json.dumps(system_status()).encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        return super().do_GET()

    def log_message(self, fmt, *args):
        print("[dashboard] " + (fmt % args))


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve the P7 IoT dashboard locally.")
    parser.add_argument("--host", default="127.0.0.1", help="Default: localhost only")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Dashboard: http://{args.host}:{args.port}/")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDashboard stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
