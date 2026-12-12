"""Vercel only finds a function if each file in api/ defines `class handler(BaseHTTPRequestHandler)` itself."""
import re
from pathlib import Path

API = Path(__file__).resolve().parent.parent / "api"


def test_every_endpoint_file_defines_a_handler_class():
    files = sorted(API.glob("*.py"))
    assert [f.stem for f in files] == ["briefing", "health", "home", "news", "summarize"]
    for file in files:
        assert re.search(r"^class handler\(BaseHTTPRequestHandler\):", file.read_text(), re.M), file.name
