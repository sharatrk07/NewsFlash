import pytest

from _lib import newsapi, providers, rss

STORY = {"id": "1", "title": "Story", "url": "https://x/1", "source": "NPR", "publishedAt": "2026-12-11T00:00:00Z", "category": "general"}


@pytest.fixture(autouse=True)
def fresh_cache():
    providers._cache.clear()


def test_india_uses_rss_without_touching_newsapi(monkeypatch):
    monkeypatch.setattr(rss, "fetch_category", lambda region, category, limit=24: [STORY])
    monkeypatch.setattr(newsapi, "top_headlines", lambda *a, **k: pytest.fail("NewsAPI must not be called for India"))
    result = providers.get_news("in", "general")
    assert result["provider"] == "rss" and result["fallback"] is False


def test_us_uses_newsapi_when_it_works(monkeypatch):
    monkeypatch.setattr(newsapi, "top_headlines", lambda category, country, limit: [STORY])
    result = providers.get_news("us", "business")
    assert result["provider"] == "newsapi" and result["fallback"] is False and result["sources"] == ["NPR"]


def test_us_falls_back_to_rss_when_newsapi_fails(monkeypatch):
    def broken(*args, **kwargs):
        raise newsapi.NewsApiError("rateLimited")
    monkeypatch.setattr(newsapi, "top_headlines", broken)
    monkeypatch.setattr(rss, "fetch_category", lambda region, category, limit=24: [STORY])
    result = providers.get_news("us", "general")
    assert result["provider"] == "rss" and result["fallback"] is True and len(result["articles"]) == 1


def test_us_falls_back_when_newsapi_returns_nothing(monkeypatch):
    monkeypatch.setattr(newsapi, "top_headlines", lambda *a, **k: [])
    monkeypatch.setattr(rss, "fetch_category", lambda region, category, limit=24: [STORY])
    assert providers.get_news("us", "general")["fallback"] is True


def test_search_falls_back_to_rss(monkeypatch):
    monkeypatch.delenv("NEWSAPI_KEY", raising=False)
    monkeypatch.setattr(rss, "search", lambda region, query, limit=24: [STORY])
    result = providers.get_news("in", "general", "budget")
    assert result["provider"] == "rss" and result["fallback"] is True


def test_results_are_cached_but_empty_answers_are_not(monkeypatch):
    calls = []
    monkeypatch.setattr(rss, "fetch_category", lambda region, category, limit=24: calls.append(1) or [STORY])
    providers.get_news("in", "general"); providers.get_news("in", "general")
    assert len(calls) == 1
    monkeypatch.setattr(rss, "fetch_category", lambda region, category, limit=24: calls.append(1) or [])
    providers.get_news("in", "sports"); providers.get_news("in", "sports")
    assert len(calls) == 3


def test_newsapi_without_a_key_raises(monkeypatch):
    monkeypatch.delenv("NEWSAPI_KEY", raising=False)
    with pytest.raises(newsapi.NewsApiError):
        newsapi.top_headlines("general")


def test_newsapi_articles_are_converted(monkeypatch):
    raw = [{"title": "Vikings win - NBC Sports", "url": "https://nbc/1", "source": {"name": "NBC Sports"}, "publishedAt": "2026-12-11T04:38:12Z",
            "description": "A win.", "urlToImage": "https://img/1.jpg", "content": "Text… [+1500 chars]"}, {"title": "[Removed]", "url": "https://x"}]
    monkeypatch.setattr(newsapi, "_get", lambda path, params: raw)
    articles = newsapi.top_headlines("sports")
    assert len(articles) == 1 and articles[0]["title"] == "Vikings win" and articles[0]["readMinutes"] == 2


def test_home_collects_every_category(monkeypatch):
    monkeypatch.setattr(rss, "fetch_category", lambda region, category, limit=24: [dict(STORY, id=category, url=f"https://x/{category}", title=category)])
    home = providers.get_home("in")
    assert set(home["categories"]) == {"general", "business", "entertainment", "health", "science", "sports", "technology"}
    assert len(providers.latest_across(home, 3)) == 3
