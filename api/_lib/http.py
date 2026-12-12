import json
from http.server import BaseHTTPRequestHandler

from .routes import handle


class Handler(BaseHTTPRequestHandler):
    """Used by the Vercel functions and the local dev server."""

    def do_GET(self):
        status, body, cache = handle(self.path)
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        if status == 200 and cache:
            self.send_header("Cache-Control", f"public, s-maxage={cache}, stale-while-revalidate={cache * 2}")
        else:
            self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):  # keep the console quiet
        pass
