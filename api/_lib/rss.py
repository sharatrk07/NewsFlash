"""RSS feeds: the main source for India and the backup when NewsAPI is unavailable."""
import re
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

import requests

from .articles import clean_text, dedupe, make_article, newest_first

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; NewsFlash/1.0)"}
NS = {"media": "http://search.yahoo.com/mrss/", "content": "http://purl.org/rss/1.0/modules/content/"}

HINDU = "https://www.thehindu.com"
BBC = "https://feeds.bbci.co.uk"
NPR = "https://feeds.npr.org"

# (publisher, feed URL) for every region and category.
FEEDS: dict[str, dict[str, list[tuple[str, str]]]] = {
    "in": {
        "general": [("The Hindu", f"{HINDU}/news/national/feeder/default.rss"), ("BBC News", f"{BBC}/news/world/asia/india/rss.xml")],
        "business": [("The Hindu", f"{HINDU}/business/feeder/default.rss")],
        "entertainment": [("The Hindu", f"{HINDU}/entertainment/feeder/default.rss")],
        "health": [("The Hindu", f"{HINDU}/sci-tech/health/feeder/default.rss")],
        "science": [("The Hindu", f"{HINDU}/sci-tech/science/feeder/default.rss")],
        "sports": [("The Hindu", f"{HINDU}/sport/feeder/default.rss")],
        "technology": [("The Hindu", f"{HINDU}/sci-tech/technology/feeder/default.rss")],
    },
    "us": {
        "general": [("NPR", f"{NPR}/1001/rss.xml"), ("BBC News", f"{BBC}/news/rss.xml")],
        "business": [("NPR", f"{NPR}/1006/rss.xml"), ("BBC News", f"{BBC}/news/business/rss.xml")],
        "entertainment": [("BBC News", f"{BBC}/news/entertainment_and_arts/rss.xml")],
        "health": [("NPR", f"{NPR}/1128/rss.xml"), ("BBC News", f"{BBC}/news/health/rss.xml")],
        "science": [("NPR", f"{NPR}/1007/rss.xml"), ("BBC News", f"{BBC}/news/science_and_environment/rss.xml")],
        "sports": [("BBC Sport", f"{BBC}/sport/rss.xml")],
        "technology": [("NPR", f"{NPR}/1019/rss.xml"), ("BBC News", f"{BBC}/news/technology/rss.xml")],
    },
}


def _text(item: ET.Element, tag: str) -> str:
    node = item.find(tag, NS)
    return (node.text or "").strip() if node is not None else ""


def _image(item: ET.Element) -> str:
    """Find the story image in the usual places, and ask for the larger BBC version."""
    for tag in ("media:content", "media:thumbnail"):
        for node in item.findall(tag, NS):
            if node.get("url") and node.get("medium", "image") == "image":
                return node.get("url", "").replace("/standard/240/", "/standard/800/")
    enclosure = item.find("enclosure")
    if enclosure is not None and (enclosure.get("type") or "").startswith("image") and enclosure.get("url"):
        return enclosure.get("url", "")
    body = _text(item, "content:encoded") + _text(item, "description")
    match = re.search(r'<img[^>]+src=["\'](https://[^"\']+)', body)
    return match.group(1) if match else ""


def parse_feed(xml: bytes, source: str, category: str) -> list[dict]:
    try:
        root = ET.fromstring(xml)
    except ET.ParseError:
        return []
    articles = []
    for item in root.iter("item"):
        article = make_article(
            title=_text(item, "title"), url=_text(item, "link").split("?")[0], source=source,
            published_at=_text(item, "pubDate"), description=clean_text(_text(item, "description"), 300),
            image=_image(item), category=category,
        )
        if article:
            articles.append(article)
    return articles


def _fetch(feed: tuple[str, str], category: str) -> list[dict]:
    source, url = feed
    try:
        response = requests.get(url, headers=HEADERS, timeout=8)
        response.raise_for_status()
    except requests.RequestException:
        return []
    return parse_feed(response.content, source, category)


def fetch_category(region: str, category: str, limit: int = 24) -> list[dict]:
    feeds = FEEDS.get(region, {}).get(category, [])
    if not feeds:
        return []
    with ThreadPoolExecutor(max_workers=len(feeds)) as pool:
        batches = list(pool.map(lambda f: _fetch(f, category), feeds))
    merged = dedupe(newest_first([a for batch in batches for a in batch]))
    return merged[:limit]


def search(region: str, query: str, limit: int = 24) -> list[dict]:
    """Search the feeds of a region. Every category is fetched, then filtered by the words in the query."""
    words = [w for w in re.split(r"\W+", query.lower()) if len(w) > 1]
    if not words:
        return []
    categories = list(FEEDS.get(region, {}))
    with ThreadPoolExecutor(max_workers=len(categories) or 1) as pool:
        groups = list(pool.map(lambda c: fetch_category(region, c, 60), categories))
    matches = [a for group in groups for a in group if all(w in f"{a['title']} {a['description']}".lower() for w in words)]
    return dedupe(newest_first(matches))[:limit]
