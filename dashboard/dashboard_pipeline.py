"""Run the P7 evaluation pipeline and publish its state for the local dashboard.

Use ``quick`` for a fast C-model smoke test or ``full`` for the complete
edge_sim evaluation.  The dashboard reads dashboard_state.json on every poll,
so no browser refresh or manual copying of CSV files is required.
"""

from __future__ import annotations

import argparse
import json
import socket
import subprocess
import sys
import time
import webbrowser
from datetime import datetime, timezone
from pathlib import Path


HERE = Path(__file__).resolve().parent   # dashboard/
ROOT = HERE.parent                        # project root
STATE = HERE / "dashboard_state.json"
OUT = ROOT / "results" / "edge" / "latest"


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def save_state(**values: object) -> None:
    old = {}
    if STATE.is_file():
        try:
            old = json.loads(STATE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    old.update(values)
    old["updated_at"] = now()
    STATE.write_text(json.dumps(old, indent=2), encoding="utf-8")


def dashboard_is_running(host: str = "127.0.0.1", port: int = 8080) -> bool:
    try:
        with socket.create_connection((host, port), timeout=0.25):
            return True
    except OSError:
        return False


def ensure_dashboard_server() -> bool:
    """Start the local-only viewer once; safe to call when it already exists."""
    if dashboard_is_running():
        return True
    flags = 0
    if sys.platform == "win32":
        flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    subprocess.Popen([sys.executable, str(HERE / "dashboard_server.py")], cwd=HERE,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     creationflags=flags)
    for _ in range(20):
        time.sleep(0.15)
        if dashboard_is_running():
            return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Run P7 and update the dashboard automatically.")
    parser.add_argument("mode", choices=("quick", "full"), nargs="?", default="quick")
    parser.add_argument("--rate", type=float, default=500, help="Assumed incoming flows per second")
    parser.add_argument("--no-browser", action="store_true", help="Start the dashboard server but do not open a browser tab")
    args = parser.parse_args()

    if ensure_dashboard_server():
        url = "http://127.0.0.1:8080/"
        print(f"Dashboard: {url}")
        if not args.no_browser:
            webbrowser.open(url)
    else:
        print("WARNING: Could not start the dashboard server on port 8080.")

    command = [sys.executable, str(ROOT / "edge" / "edge_sim.py")]
    if args.mode == "quick":
        command += ["run", "--profile", "laptop_full", "--engines", "c", "--n-c", "1000"]
    else:
        command += ["all"]
    command += ["--rate", str(args.rate), "--out", str(OUT)]

    started = now()
    save_state(status="running", mode=args.mode, started_at=started, command=command,
               message="P7 evaluation is running; the dashboard will update when results are ready.")
    print("Starting P7 pipeline…")
    print(" ".join(command))
    result = subprocess.run(command, cwd=ROOT)
    manifest_path = OUT / "test_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {}
    has_warnings = bool(manifest.get("n_warned", 0))
    if result.returncode == 0 and manifest.get("overall_pass", False):
        status = "complete_with_warnings" if has_warnings else "complete"
        message = ("Evaluation finished with Windows throttle-calibration warnings; model and export checks passed."
                   if has_warnings else "Evaluation finished. Dashboard data is current.")
        save_state(status=status, completed_at=now(), exit_code=0, message=message,
                   validation_warnings=manifest.get("n_warned", 0))
        print("Pipeline complete — refresh the dashboard or wait up to 15 seconds.")
    else:
        save_state(status="failed", completed_at=now(), exit_code=result.returncode,
                   message="Evaluation failed. Open results/edge/latest/test_manifest.json for details.")
        print("Pipeline failed; see results/edge/latest/test_manifest.json.")
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
