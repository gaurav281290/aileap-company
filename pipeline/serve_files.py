#!/usr/bin/env python3
"""Serve the FACELESS YOUTUBE folder on 127.0.0.1:8799 with CORS so the
in-app browser can fetch videos/images and attach them to YouTube Studio's file inputs."""
import http.server, functools, os
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[1])
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "https://studio.youtube.com")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        super().end_headers()
    def do_OPTIONS(self):
        self.send_response(204); self.send_header("Access-Control-Allow-Headers", "*"); self.end_headers()
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", 8799), functools.partial(H, directory=ROOT)).serve_forever()
