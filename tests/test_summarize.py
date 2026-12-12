import pytest

from _lib import summarize
from _lib.summarize import UnsafeUrl, extract_text, split_sentences, summarize_text, validate_public_url


@pytest.mark.parametrize("url", [
    "http://127.0.0.1:8080/", "http://localhost/", "file:///etc/passwd", "http://169.254.169.254/latest/meta-data",
    "ftp://example.com/x", "http://[::1]/", "http://10.0.0.5/", "https://example.com:8443/",
])
def test_unsafe_addresses_are_refused(url):
    with pytest.raises(UnsafeUrl):
        validate_public_url(url)


def test_abbreviations_do_not_split_sentences():
    parts = split_sentences("Dr. Rao said the plan was ready. The U.S. team agreed with the proposal on Monday.")
    assert len(parts) == 2


def test_page_furniture_is_dropped():
    text = "Updated - December 12, 2026 10:00 am IST. Photo Credit: The Hindu. Comments have to be in English, and in full sentences. The council approved the new road project after a long debate."
    parts = split_sentences(text)
    assert parts == ["The council approved the new road project after a long debate."]


def test_extract_text_skips_menus_and_account_notes():
    html = """<html><body><nav><p>Home news sports business entertainment world opinion more links</p></nav>
    <article><p>The city council voted on Tuesday to widen the main road near the station.</p>
    <p>Users can access their older comments by logging into their accounts on Vuukle today.</p>
    <p>Officials said the new lane would reduce travel time for thousands of daily commuters.</p>
    <p>Work is expected to begin in March and finish before the monsoon season starts again.</p></article></body></html>"""
    text = extract_text(html)
    assert "widen the main road" in text and "Vuukle" not in text and "Home news" not in text


def test_summary_prefers_the_lead_and_avoids_repeats():
    text = ("The city council approved a new metro line on Tuesday after months of debate. "
            "The metro line will connect the airport with the old town. "
            "The council approved the new metro line on Tuesday after months of debate, officials said. "
            "Weather was mild across the region with light winds in the evening. "
            "Construction is expected to take four years and cost billions of rupees.")
    summary = summarize_text(text, count=3)
    assert summary[0].startswith("The city council approved")
    assert len(summary) == 3
    assert not (summary[0] and "officials said" in " ".join(summary))


def test_short_text_gives_no_summary():
    assert summarize_text("Too short.") == []


def test_unreadable_page_falls_back_to_the_description(monkeypatch):
    def refuse(url):
        raise UnsafeUrl("blocked")
    monkeypatch.setattr(summarize, "fetch_html", refuse)
    result = summarize.summarize_article("http://127.0.0.1/", "Rain floods roads", "Heavy rain hit the city overnight. Schools are shut.")
    assert result["basedOn"] == "preview" and result["summary"]
    assert 1 <= result["mood"]["score"] <= 10
