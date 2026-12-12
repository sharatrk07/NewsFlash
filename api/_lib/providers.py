"""Decides where each request gets its news: NewsAPI, or RSS feeds when NewsAPI cannot answer.

India uses RSS first (The Hindu and BBC), because the free NewsAPI plan has no India headlines.
The US uses NewsAPI first and falls back to NPR and BBC feeds if the key is missing or the daily
quota is used up. Results are kept in memory for 30 minutes to save that quota.
"""
import time
from concurrent.futures import ThreadPoolExecutor

from . import newsapi, rss
from .articles import CATEGORIES, dedupe, newest_first

REGIONS = ("in", "us")
CACHE_SECONDS = 1800
_cache: dict[tuple, tuple[float, dict]] = {}


def _remember(key: tuple, load) -> dict:
    hit = _cache.get(key)
    if hit and time.time() - hit[0] < CACHE_SECONDS:
        return hit[1]
    result = load()
    if result["articles"]:  # never keep an empty answer, so a temporary failure heals quickly
        _cache[key] = (time.time(), result)
    return result


def _result(provider: str, articles: list[dict], fallback: bool = False) -> dict:
    sources = sorted({a["source"] for a in articles})
    return {"provider": provider, "fallback": fallback, "sources": sources, "articles": articles}


def _headlines(region: str, category: str, limit: int) -> dict:
    if region == "in":
        return _result("rss", rss.fetch_category(region, category, limit))
    try:
        articles = newsapi.top_headlines(category, "us", limit)
        if articles:
            return _result("newsapi", articles)
    except newsapi.NewsApiError:
        pass
    return _result("rss", rss.fetch_category(region, category, limit), fallback=True)


def _search(region: str, query: str, limit: int) -> dict:
    try:
        articles = newsapi.search(query, region, limit)
        if articles:
            return _result("newsapi", articles)
    except newsapi.NewsApiError:
        pass
    return _result("rss", rss.search(region, query, limit), fallback=True)


def get_news(region: str, category: str = "general", query: str | None = None, limit: int = 24) -> dict:
    if query:
        return _remember(("search", region, query.lower(), limit), lambda: _search(region, query, limit))
    return _remember(("top", region, category, limit), lambda: _headlines(region, category, limit))


def get_home(region: str, limit: int = 12) -> dict:
    with ThreadPoolExecutor(max_workers=len(CATEGORIES)) as pool:
        results = list(pool.map(lambda c: get_news(region, c, None, limit), CATEGORIES))
    by_category = {c: r["articles"] for c, r in zip(CATEGORIES, results)}
    everything = dedupe([a for r in results for a in r["articles"]])
    return {
        "provider": "mixed" if len({r["provider"] for r in results}) > 1 else results[0]["provider"],
        "fallback": any(r["fallback"] for r in results),
        "sources": sorted({a["source"] for a in everything}),
        "categories": by_category,
    }


def latest_across(home: dict, count: int) -> list[dict]:
    """The newest stories from every category, one list, no duplicates."""
    return newest_first(dedupe([a for items in home["categories"].values() for a in items]))[:count]
