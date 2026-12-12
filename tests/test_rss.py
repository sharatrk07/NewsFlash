from _lib import rss

HINDU = b"""<?xml version="1.0"?><rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>
<item><title>Rain floods roads in Chennai</title><description>&lt;p&gt;Heavy rain hit the city.&lt;/p&gt;</description>
<link>https://www.thehindu.com/news/a.ece</link><pubDate>Sat, 12 Dec 2026 13:41:38 +0530</pubDate>
<media:content url="https://th-i.thgim.com/a.jpg" medium="image" height="675"/></item>
<item><title>Second story</title><description>Text</description><link>https://www.thehindu.com/news/b.ece</link><pubDate>Sat, 12 Dec 2026 10:00:00 +0530</pubDate></item>
</channel></rss>"""

BBC = b"""<?xml version="1.0"?><rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>
<item><title>Talks resume</title><description>Leaders meet.</description><link>https://www.bbc.co.uk/news/articles/abc?at_medium=RSS</link>
<pubDate>Fri, 11 Dec 2026 23:37:14 GMT</pubDate><media:thumbnail width="240" height="134" url="https://ichef.bbci.co.uk/ace/standard/240/cpsprodpb/x.jpg"/></item>
</channel></rss>"""


def test_parse_feed_reads_stories_and_images():
    items = rss.parse_feed(HINDU, "The Hindu", "general")
    assert [i["title"] for i in items] == ["Rain floods roads in Chennai", "Second story"]
    assert items[0]["image"] == "https://th-i.thgim.com/a.jpg"
    assert items[0]["description"] == "Heavy rain hit the city."
    assert items[0]["publishedAt"] == "2026-12-12T08:11:38Z"
    assert items[1]["image"] == ""


def test_bbc_thumbnails_are_upgraded_and_tracking_is_removed():
    item = rss.parse_feed(BBC, "BBC News", "general")[0]
    assert "/standard/800/" in item["image"]
    assert item["url"] == "https://www.bbc.co.uk/news/articles/abc"


def test_broken_xml_gives_no_stories():
    assert rss.parse_feed(b"<rss><channel><item>", "X", "general") == []


def test_every_region_has_a_feed_for_every_category():
    from _lib.articles import CATEGORIES
    for region in ("in", "us"):
        for category in CATEGORIES:
            assert rss.FEEDS[region][category], (region, category)


def test_fetch_category_merges_feeds_newest_first(monkeypatch):
    monkeypatch.setattr(rss, "_fetch", lambda feed, category: rss.parse_feed(HINDU if feed[0] == "The Hindu" else BBC, feed[0], category))
    items = rss.fetch_category("in", "general")
    assert [i["source"] for i in items] == ["The Hindu", "The Hindu", "BBC News"]


def test_search_matches_every_word(monkeypatch):
    monkeypatch.setattr(rss, "fetch_category", lambda region, category, limit=24: rss.parse_feed(HINDU, "The Hindu", category) if category == "general" else [])
    assert [a["title"] for a in rss.search("in", "rain chennai")] == ["Rain floods roads in Chennai"]
    assert rss.search("in", "cricket") == []
    assert rss.search("in", "  ") == []
