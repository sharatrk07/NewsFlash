"""Run the API on your computer: python3 scripts/dev_api.py  (the Vite dev server proxies /api to it)."""
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "api"))

for name in (".env.local", ".env"):  # a tiny .env reader so no extra package is needed
    env_file = ROOT / name
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip("\"'"))

from _lib.http import respond  # noqa: E402


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        respond(self)

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    port = int(os.environ.get("API_PORT", "8787"))
    print(f"NewsFlash API on http://127.0.0.1:{port}  (NewsAPI key {'found' if os.environ.get('NEWSAPI_KEY') else 'not set: using backup feeds'})")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
