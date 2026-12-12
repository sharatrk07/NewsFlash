import os
import sys
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from _lib.http import respond  # noqa: E402


# Vercel looks for a class with exactly this name and base class in every file in api/.
class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        respond(self)

    def log_message(self, *args):
        pass
