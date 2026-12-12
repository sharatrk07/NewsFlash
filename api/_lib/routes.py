"""One place that checks the request and decides the answer, so every host (Vercel or the local server) behaves the same."""
from urllib.parse import parse_qs, urlparse

from . import briefing, providers
from .articles import CATEGORIES
from .summarize import summarize_article

# How long a CDN may keep an answer (seconds). Summaries never change for a given link, so they can be kept longer.
CACHE = {"/api/news": 900, "/api/home": 900, "/api/briefing": 1800, "/api/summarize": 21600, "/api/health": 0}


class BadRequest(Exception):
    pass


def _one(params: dict, key: str, default: str = "") -> str:
    return (params.get(key) or [default])[0].strip()


def _region(params: dict) -> str:
    region = _one(params, "region", "in")
    if region not in providers.REGIONS:
        raise BadRequest("region must be 'in' or 'us'")
    return region


def handle(raw_path: str) -> tuple[int, dict, int]:
    """Return (status, body, cache seconds) for a request path with its query string."""
    parsed = urlparse(raw_path)
    path, params = parsed.path.rstrip("/") or "/", parse_qs(parsed.query)
    try:
        if path == "/api/health":
            return 200, {"ok": True}, 0
        if path == "/api/home":
            return 200, providers.get_home(_region(params)), CACHE[path]
        if path == "/api/news":
            category, query = _one(params, "category", "general"), _one(params, "q")
            if category not in CATEGORIES:
                raise BadRequest("unknown category")
            if len(query) > 80:
                raise BadRequest("search is too long")
            return 200, providers.get_news(_region(params), category, query), CACHE[path]
        if path == "/api/briefing":
            return 200, briefing.get_briefing(_region(params)), CACHE[path]
        if path == "/api/summarize":
            url = _one(params, "url")
            if not url or len(url) > 2000:
                raise BadRequest("url is required")
            result = summarize_article(url, _one(params, "title")[:300], _one(params, "description")[:1000])
            return 200, result, CACHE[path]
        return 404, {"error": "not found"}, 0
    except BadRequest as problem:
        return 400, {"error": str(problem)}, 0
    except Exception:
        return 502, {"error": "The news sources are not answering. Please try again in a moment."}, 0
