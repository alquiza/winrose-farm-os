from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from modules.cmdb_itsm.service import upsert_ci
from modules.edge_sync.db import connect_db, init_schema, integrity_ok
from modules.energy_grid.service import ensure_node
from modules.swine_herd.service import herd_summary

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "shared" / "schemas"

HTML_PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><title>WinRose Farm ERP</title>
<style>body{font-family:system-ui,sans-serif;background:#0f172a;color:#e2e8f0;padding:24px}
.card{max-width:720px;margin:auto;background:#1e293b;padding:20px;border-radius:12px}
pre{background:#0b1120;padding:12px;border-radius:8px;overflow:auto}</style></head>
<body><div class="card"><h1>WinRose Farm ERP (Offline API)</h1>
<p>Endpoints: <code>/health</code>, <code>/api/state</code>, <code>/metrics</code></p>
<pre id="out">Loading...</pre>
<script>fetch('/api/state').then(r=>r.json()).then(d=>out.textContent=JSON.stringify(d,null,2));</script>
</div></body></html>"""


def build_handler(db_path: str):
    conn = connect_db(db_path)
    init_schema(conn, SCHEMAS_DIR)
    ensure_node(
        conn,
        node_id="BATT-LFP-01",
        node_role="BATTERY",
        nominal_v=12.8,
        rated_capacity_ah=100.0,
        location_zone="WORKSHOP_LAB",
    )
    upsert_ci(
        conn,
        ci_id="CI-SRV-TERMUX",
        ci_class="COMPUTE",
        name="Infinix X6731 Termux Edge",
        owner_role="Platform",
        environment="EDGE_OFFLINE",
        health_status="HEALTHY",
    )

    class Handler(BaseHTTPRequestHandler):
        def _send_json(self, code: int, payload: dict) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path == "/":
                body = HTML_PAGE.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif path == "/health":
                self._send_json(200, {"status": "ok", "db_integrity": integrity_ok(conn)})
            elif path == "/api/state":
                events = conn.execute("SELECT COUNT(*) AS c FROM event_log;").fetchone()["c"]
                tickets = conn.execute("SELECT COUNT(*) AS c FROM itsm_tickets WHERE status='OPEN';").fetchone()["c"]
                self._send_json(200, {
                    "service": "winrose-farm-os",
                    "mode": "offline-first",
                    "db_integrity": integrity_ok(conn),
                    "events_count": events,
                    "open_tickets": tickets,
                    "swine": herd_summary(conn),
                })
            elif path == "/metrics":
                events = conn.execute("SELECT COUNT(*) AS c FROM event_log;").fetchone()["c"]
                tickets = conn.execute("SELECT COUNT(*) AS c FROM itsm_tickets WHERE status='OPEN';").fetchone()["c"]
                body = (
                    "# HELP winrose_events_total Total append-only ledger events\n"
                    "# TYPE winrose_events_total counter\n"
                    f"winrose_events_total {events}\n"
                    "# HELP winrose_open_tickets_total Open ITSM tickets\n"
                    f"winrose_open_tickets_total {tickets}\n"
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; version=0.0.4")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                self._send_json(404, {"error": "not_found"})

        def log_message(self, fmt: str, *args) -> None:
            return

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser(description="WinRose Farm ERP offline API server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8443)
    parser.add_argument("--db", default="/tmp/winrose_dev.db")
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), build_handler(args.db))
    print(f"WinRose ERP listening on http://{args.host}:{args.port} (db={args.db})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
