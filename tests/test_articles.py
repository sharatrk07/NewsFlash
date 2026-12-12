from _lib.articles import clean_text, clean_title, dedupe, make_article, parse_time, read_minutes


def test_clean_text_removes_tags_and_entities():
    assert clean_text("<p>Fish &amp; <b>chips</b>  now</p>") == "Fish & chips now"


def test_clean_text_shortens_at_a_word():
    shortened = clean_text("one two three four five six", limit=14)
    assert shortened.endswith("…") and len(shortened) <= 14


def test_publisher_suffix_is_removed_only_when_it_matches_the_source():
    assert clean_title("Vikings win 10-9 - NBC Sports", "NBCSports.com") == "Vikings win 10-9"
    assert clean_title("Plan A - Plan B explained", "CNBC") == "Plan A - Plan B explained"


def test_times_are_converted_to_utc():
    assert parse_time("Sat, 12 Dec 2026 13:41:38 +0530") == "2026-12-12T08:11:38Z"
    assert parse_time("2026-12-11T07:03:33Z") == "2026-12-11T07:03:33Z"


def test_reading_time_uses_the_hidden_character_count():
    assert read_minutes("Some text here… [+2501 chars]") == 2
    assert read_minutes("No hint in this one") is None
    assert read_minutes(None) is None


def test_make_article_builds_the_common_shape():
    article = make_article(title="Rain floods roads - The Hindu", url="https://example.com/a?x=1", source="The Hindu",
                           published_at="2026-12-11T07:03:33Z", description="<p>Heavy rain.</p>", image="https://img/x.jpg", category="general")
    assert article["title"] == "Rain floods roads"
    assert article["description"] == "Heavy rain."
    assert article["mood"]["score"] <= 5
    assert len(article["id"]) == 12 and article["image"] == "https://img/x.jpg"


def test_unusable_stories_are_dropped():
    base = dict(source="X", published_at=None, description="", image="", category="general")
    assert make_article(title="[Removed]", url="https://example.com", **base) is None
    assert make_article(title="Fine", url="javascript:alert(1)", **base) is None
    assert make_article(title="", url="https://example.com", **base) is None


def test_insecure_images_are_not_used():
    article = make_article(title="Fine", url="https://example.com", source="X", published_at=None, description="", image="http://img/x.jpg", category="general")
    assert article["image"] == ""


def test_duplicates_are_removed():
    a = {"title": "Same story!", "url": "https://a"}
    b = {"title": "same story", "url": "https://b"}
    c = {"title": "Another", "url": "https://c"}
    assert [x["url"] for x in dedupe([a, b, c])] == ["https://a", "https://c"]
