from _lib import briefing, providers, routes

ARTICLE = {"id": "a", "title": "T", "url": "https://x/a", "source": "S", "publishedAt": "2026-12-11T00:00:00Z", "description": "Desc text here.",
           "category": "general", "image": "", "readMinutes": None, "mood": {"score": 7, "emoji": "😊", "label": "Good news"}}


def test_health():
    assert routes.handle("/api/health")[0] == 200


def test_unknown_path_is_404():
    assert routes.handle("/api/nope")[0] == 404


def test_bad_parameters_are_rejected_before_any_work(monkeypatch):
    monkeypatch.setattr(providers, "get_news", lambda *a, **k: (_ for _ in ()).throw(AssertionError("should not run")))
    assert routes.handle("/api/news?region=fr")[0] == 400
    assert routes.handle("/api/news?category=weird")[0] == 400
    assert routes.handle("/api/news?q=" + "x" * 81)[0] == 400
    assert routes.handle("/api/summarize")[0] == 400


def test_news_defaults_to_india_general(monkeypatch):
    seen = {}
    monkeypatch.setattr(providers, "get_news", lambda region, category, query: seen.update(region=region, category=category, query=query) or {"articles": []})
    status, _, cache = routes.handle("/api/news")
    assert status == 200 and cache > 0 and seen == {"region": "in", "category": "general", "query": ""}


def test_source_failures_become_a_friendly_502(monkeypatch):
    monkeypatch.setattr(providers, "get_home", lambda region: (_ for _ in ()).throw(RuntimeError("boom")))
    status, body, cache = routes.handle("/api/home?region=us")
    assert status == 502 and "boom" not in body["error"] and cache == 0


def test_summarize_blocks_private_addresses():
    status, body, _ = routes.handle("/api/summarize?url=http://127.0.0.1:9/&title=Hi&description=A%20long%20enough%20description%20for%20the%20fallback.")
    assert status == 200 and body["basedOn"] == "preview"


def test_briefing_takes_one_story_per_topic(monkeypatch):
    home = {"provider": "rss", "fallback": False, "sources": [], "categories": {
        c: [dict(ARTICLE, id=c, category=c, url=f"https://x/{c}")] for c in ["general", "business", "sports", "technology", "science", "health", "entertainment"]}}
    monkeypatch.setattr(providers, "get_home", lambda region: home)
    monkeypatch.setattr(briefing, "summarize_article", lambda url, title, description, count=3: {"summary": ["One.", "Two."], "basedOn": "article", "readMinutes": 2, "mood": {"score": 6, "emoji": "🙂", "label": "Pleasant"}})
    result = briefing.get_briefing("in")
    assert [s["category"] for s in result["stories"]] == ["general", "business", "sports", "technology", "science"]
    assert result["mood"]["score"] == 6 and all(s["summary"] == ["One.", "Two."] for s in result["stories"])


def test_briefing_survives_a_failing_summary(monkeypatch):
    home = {"provider": "rss", "fallback": False, "sources": [], "categories": {"general": [ARTICLE]}}
    monkeypatch.setattr(providers, "get_home", lambda region: home)
    monkeypatch.setattr(briefing, "summarize_article", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("slow")))
    stories = briefing.get_briefing("in")["stories"]
    assert stories[0]["summary"] == ["Desc text here."] and stories[0]["basedOn"] == "preview"
