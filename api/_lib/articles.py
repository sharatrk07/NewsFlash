"""One common shape for a story, whichever provider it came from."""
import hashlib
import html
import math
import re
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

from .mood import mood_info, mood_score

CATEGORIES = ["general", "business", "entertainment", "health", "science", "sports", "technology"]
_TAGS = re.compile(r"<[^>]+>")
_SPACES = re.compile(r"\s+")
_HIDDEN_CHARS = re.compile(r"\s*\[\+\d+ chars\]\s*$")
_CHARS_LEFT = re.compile(r"\[\+(\d+) chars\]")
WORDS_PER_MINUTE = 220


def clean_text(value: str | None, limit: int | None = None) -> str:
    text = _TAGS.sub(" ", html.unescape(value or ""))
    text = _SPACES.sub(" ", text).strip()
    if limit and len(text) > limit:
        text = text[: limit - 1].rsplit(" ", 1)[0].rstrip(",;: ") + "…"
    return text


def clean_title(title: str | None, source: str) -> str:
    """NewsAPI adds " - Publisher" to every headline, so remove it when it repeats the source."""
    text = clean_text(title)
    match = re.search(r"\s+[-–|]\s+([^-–|]{2,60})$", text)
    squash = lambda value: re.sub(r"[^a-z0-9]", "", value.lower())
    tail, name = squash(match.group(1)) if match else "", squash(source)
    if match and tail and name and (tail in name or name in tail):
        text = text[: match.start()].rstrip()
    return text


def parse_time(value: str | None) -> str:
    """Return an ISO 8601 UTC time, or the current time if the value cannot be read."""
    if value:
        try:
            moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            try:
                moment = parsedate_to_datetime(value)
            except (TypeError, ValueError):
                moment = None
        if moment:
            if moment.tzinfo is None:
                moment = moment.replace(tzinfo=timezone.utc)
            return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_minutes(content: str | None) -> int | None:
    """Estimate the reading time from NewsAPI's truncated content, which says how many characters are hidden."""
    if not content:
        return None
    hidden = _CHARS_LEFT.search(content)
    if not hidden:
        return None
    visible = len(_HIDDEN_CHARS.sub("", content))
    return max(1, math.ceil((visible + int(hidden.group(1))) / 6 / WORDS_PER_MINUTE))


def make_article(*, title: str, url: str, source: str, published_at: str | None, description: str | None,
                 image: str | None, category: str, content: str | None = None) -> dict | None:
    title = clean_title(title, source)
    if not title or not url.startswith(("http://", "https://")) or title == "[Removed]":
        return None
    description = clean_text(description, 300)
    if description.lower() == title.lower():
        description = ""
    image = image if image and image.startswith("https://") else ""
    return {
        "id": hashlib.md5(url.encode()).hexdigest()[:12],
        "title": title,
        "url": url,
        "source": source,
        "publishedAt": parse_time(published_at),
        "description": description,
        "image": image,
        "category": category,
        "readMinutes": read_minutes(content),
        "mood": mood_info(mood_score(title, description)),
    }


def dedupe(articles: list[dict]) -> list[dict]:
    seen, unique = set(), []
    for article in articles:
        key = re.sub(r"\W+", "", article["title"].lower())[:60]
        if key not in seen and article["url"] not in seen:
            seen.update((key, article["url"]))
            unique.append(article)
    return unique


def newest_first(articles: list[dict]) -> list[dict]:
    return sorted(articles, key=lambda a: a["publishedAt"], reverse=True)
