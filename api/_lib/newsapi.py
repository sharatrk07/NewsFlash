"""NewsAPI.org: US headlines and search. The free plan does not return headlines for India."""
import os

import requests

from .articles import make_article

BASE = "https://newsapi.org/v2"
INDIAN_SITES = "thehindu.com,ndtv.com,hindustantimes.com,indianexpress.com,timesofindia.indiatimes.com,livemint.com"


class NewsApiError(Exception):
    """Raised when NewsAPI cannot give an answer (no key, quota used up, network problem)."""


def _get(path: str, params: dict) -> list[dict]:
    key = os.environ.get("NEWSAPI_KEY", "").strip()
    if not key:
        raise NewsApiError("NEWSAPI_KEY is not set")
    try:
        response = requests.get(f"{BASE}/{path}", params=params, headers={"X-Api-Key": key}, timeout=8)
        data = response.json()
    except (requests.RequestException, ValueError) as exc:
        raise NewsApiError(str(exc)) from exc
    if data.get("status") != "ok":
        raise NewsApiError(data.get("code") or data.get("message") or "unknown error")
    return data.get("articles", [])


def _convert(raw: list[dict], category: str) -> list[dict]:
    articles = []
    for item in raw:
        article = make_article(
            title=item.get("title") or "", url=item.get("url") or "", source=(item.get("source") or {}).get("name") or "News",
            published_at=item.get("publishedAt"), description=item.get("description"), image=item.get("urlToImage"),
            category=category, content=item.get("content"),
        )
        if article:
            articles.append(article)
    return articles


def top_headlines(category: str, country: str = "us", limit: int = 24) -> list[dict]:
    return _convert(_get("top-headlines", {"country": country, "category": category, "pageSize": limit}), category)


def search(query: str, region: str, limit: int = 24) -> list[dict]:
    params = {"q": query, "language": "en", "sortBy": "publishedAt", "pageSize": limit}
    if region == "in":
        params["domains"] = INDIAN_SITES
    return _convert(_get("everything", params), "general")
