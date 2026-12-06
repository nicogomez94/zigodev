#!/usr/bin/env python3
"""On-demand status endpoint for the static portfolio."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from check_project_status import check_all

ALLOWED_ORIGINS = {
    "https://zigodev.com.ar",
    "https://www.zigodev.com.ar",
    "https://zigodev-static.onrender.com",
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/health":
            payload = {"ok": True}
        elif path == "/api/project-status":
            try:
                payload = check_all()
            except Exception:
                self.send_error(500, "No se pudo comprobar el portfolio")
                return
        else:
            self.send_error(404)
            return

        data = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        origin = self.headers.get("Origin")
        if origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", "10000"))), Handler).serve_forever()
