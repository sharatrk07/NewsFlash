"""The 5-minute briefing: five top stories, one per topic, each with a short summary."""
from concurrent.futures import ThreadPoolExecutor

from . import providers
from .articles import CATEGORIES
from .mood import mood_info
from .summarize import summarize_article

TOPICS = ["general", "business", "sports", "technology", "science", "health", "entertainment"]


def _pick(home: dict, count: int) -> list[dict]:
    """The newest story from each topic, taking topics in order until there are enough."""
    picked, seen = [], set()
    for category in TOPICS:
        for article in home["categories"].get(category, []):
            if article["id"] not in seen:
                picked.append(article)
                seen.add(article["id"])
                break
        if len(picked) == count:
            break
    return picked


def _brief(article: dict) -> dict:
    try:
        result = summarize_article(article["url"], article["title"], article.get("description", ""), count=2)
    except Exception:  # one slow site must never break the whole briefing
        result = {"summary": [article["description"]] if article.get("description") else [], "basedOn": "preview", "readMinutes": None, "mood": article["mood"]}
    return {**article, "summary": result["summary"], "basedOn": result["basedOn"], "mood": result["mood"]}


def get_briefing(region: str, count: int = 5) -> dict:
    home = providers.get_home(region)
    with ThreadPoolExecutor(max_workers=count) as pool:
        stories = list(pool.map(_brief, _pick(home, count)))
    scores = [story["mood"]["score"] for story in stories]
    average = round(sum(scores) / len(scores)) if scores else 5
    minutes = max(1, round(sum(len(" ".join(s["summary"]).split()) for s in stories) / 220 + 0.5))
    return {"provider": home["provider"], "fallback": home["fallback"], "mood": mood_info(average), "readMinutes": minutes,
            "categories": [c for c in CATEGORIES if c in {s["category"] for s in stories}], "stories": stories}
