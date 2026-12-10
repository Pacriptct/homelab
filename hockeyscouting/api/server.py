"""Tiny state store for the hockey board: GET/PUT /api/state (statuses, notes, templates).

LAN only, one user. PUTs are merged per player by timestamp, so two devices can't clobber each other.
Stored in /data/state.json (atomic writes), plus one dated copy per day, last 14 kept.
"""
import json
import os
import time
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock

DATA = Path("/data")
STATE = DATA / "state.json"
LOCK = Lock()
MAX = 5 * 1024 * 1024


def load():
    try:
        return json.loads(STATE.read_text())
    except Exception:
        return {"tracking": {}, "templates": None, "templates_ts": 0}


def save(s):
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(s))
    os.replace(tmp, STATE)
    daily = DATA / f"state-{date.today()}.json"
    if not daily.exists():
        daily.write_text(json.dumps(s))
        for old in sorted(DATA.glob("state-*.json"))[:-14]:
            old.unlink()


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.split("?")[0] != "/api/state":
            return self._send(404, {"error": "not found"})
        with LOCK:
            self._send(200, load())

    def do_PUT(self):
        if self.path.split("?")[0] != "/api/state":
            return self._send(404, {"error": "not found"})
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX:
            return self._send(413, {"error": "bad size"})
        try:
            inc = json.loads(self.rfile.read(n))
            if not isinstance(inc.get("tracking", {}), dict):
                raise ValueError
        except Exception:
            return self._send(400, {"error": "bad json"})
        with LOCK:
            s = load()
            for pid, t in (inc.get("tracking") or {}).items():
                if isinstance(t, dict):
                    cur = s["tracking"].get(pid)
                    if cur is None or (t.get("ts") or 0) >= (cur.get("ts") or 0):
                        s["tracking"][pid] = t
            if inc.get("templates") and (inc.get("templates_ts") or 0) >= (s.get("templates_ts") or 0):
                s["templates"] = inc["templates"]
                s["templates_ts"] = inc.get("templates_ts") or int(time.time() * 1000)
            save(s)
            self._send(200, {"ok": True, "players": len(s["tracking"])})

    def log_message(self, *args):
        pass


ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
