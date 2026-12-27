"""Local server for the pixel-art Agent Office supervision board.

Serves work/office and regenerates the live status on request:

    GET /api/status          -> current snapshot (recomputed, no caching)
    GET /api/events          -> recent file activity as office speech events
    GET /office_status.json  -> static snapshot fallback

Usage (from project root): python -I tools/office_server.py [port]
"""
from __future__ import annotations

import http.server
import json
import os
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
OFFICE = ROOT / "work" / "office"
sys.path.insert(0, str(ROOT / "tools"))
import office_status  # noqa: E402

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
LAST_BUILD = 0.0
CACHE = None
TTL = 2.0

STAGE_SPEECH = {
    "0": "还没找到官网材料",
    "1": "材料找好了，等着抄",
    "2": "正在读当季原文",
    "3": "一条条核对引文和数字",
    "4": "核对过了，接着整理",
    "5": "整理好了，等着进表格",
}


def snapshot():
    global LAST_BUILD, CACHE
    now = time.time()
    if CACHE is None or now - LAST_BUILD > TTL:
        CACHE = office_status.build()
        LAST_BUILD = now
    return CACHE


def events(limit=40):
    """Recent company-quarter file activity, newest first (both pipelines)."""
    data = snapshot()
    out = []
    fm = data.get("full_material") or {}
    for r in fm.get("recent") or []:
        for step in ("check", "write", "read"):
            s = (r.get("steps") or {}).get(step) or {}
            age = s.get("age_min")
            if age is None or age > 90 or not s.get("done"):
                continue
            out.append({
                "age_min": round(age),
                "slug": r["slug"],
                "quarter": r["quarter"],
                "stage": 2 if step == "read" else 4 if step == "write" else 3,
                "text": (f"{r['company_quarter']}｜"
                         + {"read": "通读原文", "write": "挑要点成稿", "check": "独立复核"}[step]
                         + f"｜{s['done']}/{s['total']}"),
                "blocked": False,
            })
    for r in data["rows"]:
        if r["age_min"] is None or r["age_min"] > 90:
            continue
        u = r["usage"]
        tok = sum((u.get(t) or {}).get("out") or 0 for t in ("facts", "info"))
        detail = f"{r['company_quarter']}｜{STAGE_SPEECH[str(r['stage'])]}"
        if tok:
            detail += f"｜HY4 {tok:,} tok"
        if r["blockers"]:
            detail += f"｜{'、'.join(r['blockers'])}"
        out.append({
            "age_min": r["age_min"],
            "slug": r["slug"],
            "quarter": r["quarter"],
            "stage": r["stage"],
            "text": detail,
            "blocked": bool(r["blockers"]),
        })
    out.sort(key=lambda x: x["age_min"])
    return out[:limit]


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(OFFICE), **kw)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/status":
            return self.json(snapshot())
        if path == "/api/events":
            return self.json({"generated_at": time.strftime("%H:%M:%S"), "events": events()})
        if path == "/api/version":
            f = OFFICE / "index.html"
            return self.json({"version": int(f.stat().st_mtime) if f.is_file() else 0})
        if path == "/favicon.ico":
            self.send_response(204)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        return super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, must-revalidate")
        super().end_headers()

    def json(self, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        if "/api/" in (args[0] if args else ""):
            return
        super().log_message(fmt, *args)


if __name__ == "__main__":
    os.chdir(ROOT)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Agent Office: http://localhost:{PORT}/index.html", flush=True)
    srv.serve_forever()
