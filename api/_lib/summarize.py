"""Fetch a news article safely and write a short extractive summary of it.

The summary is made of the article's own most important sentences, ranked with TF-IDF and
TextRank, with a bonus for sentences near the top because news puts the key facts first.
"""
import ipaddress
import math
import re
import socket
from urllib.parse import urljoin, urlparse

import numpy as np
import requests
from bs4 import BeautifulSoup

from .articles import WORDS_PER_MINUTE, clean_text
from .mood import mood_info, mood_score

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; NewsFlash/1.0)", "Accept": "text/html,application/xhtml+xml"}
MAX_BYTES = 1_500_000
TIMEOUT = 8
MAX_REDIRECTS = 3
MAX_SENTENCES = 80


class UnsafeUrl(ValueError):
    """The address is not a public web page, so the server refuses to fetch it."""


def validate_public_url(url: str) -> str:
    """Only plain web pages on the public internet are allowed (never localhost or internal networks)."""
    parts = urlparse(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise UnsafeUrl("Only http and https links are allowed")
    if parts.port not in (None, 80, 443):
        raise UnsafeUrl("Unusual ports are not allowed")
    try:
        addresses = {info[4][0] for info in socket.getaddrinfo(parts.hostname, None)}
    except socket.gaierror as exc:
        raise UnsafeUrl("The address could not be found") from exc
    for address in addresses:
        ip = ipaddress.ip_address(address)
        if ip.version == 6 and ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        if not ip.is_global:
            raise UnsafeUrl("That address is not a public web page")
    return url


def fetch_html(url: str) -> str:
    """Download a page, checking every redirect, and stop reading after MAX_BYTES."""
    for _ in range(MAX_REDIRECTS + 1):
        validate_public_url(url)
        with requests.get(url, headers=HEADERS, timeout=TIMEOUT, stream=True, allow_redirects=False) as response:
            if response.is_redirect and response.headers.get("location"):
                url = urljoin(url, response.headers["location"])
                continue
            response.raise_for_status()
            if "html" not in response.headers.get("content-type", "html").lower():
                raise requests.RequestException("Not a web page")
            body = b""
            for chunk in response.iter_content(65536):
                body += chunk
                if len(body) >= MAX_BYTES:
                    break
            return body.decode(response.encoding or "utf-8", errors="replace")
    raise requests.RequestException("Too many redirects")


# ---------------------------------------------------------------- reading the page
_NOISE = re.compile(r"subscribe|sign up|newsletter|cookie|all rights reserved|advertisement|follow us|click here|copyright|read more|also read|download the app", re.I)
# Short paragraphs about accounts and comments (never part of a story).
_ACCOUNT = re.compile(r"subscription|premium stories|comments|vuukle|log ?in|terms of use|privacy policy|your account", re.I)
_DROP_CAP = re.compile(r"^([A-Z])\s+(?=[a-z]{2})")


def extract_text(html: str) -> str:
    """The article's paragraphs, without menus, adverts and other page furniture."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "aside", "form", "header", "noscript", "figure", "iframe", "svg"]):
        tag.decompose()
    for root in (soup.find("article"), soup.find("main"), soup.body, soup):
        if root is None:
            continue
        paragraphs = [_DROP_CAP.sub(r"\1", clean_text(p.get_text(" "))) for p in root.find_all("p")]
        kept = [p for p in paragraphs if len(p.split()) >= 8 and not (len(p.split()) < 40 and _NOISE.search(p))
                and not (len(p.split()) < 30 and _ACCOUNT.search(p))]
        if len(kept) >= 3:
            return "\n".join(kept)
    return ""


# Lines that belong to the website, not to the story.
_CHROME = re.compile(r"^(updated|published)\s*[-–:]|register and login|community guidelines|abide by|to post comments|photo credit|"
                     r"all rights reserved|sign in to|log in to|subscribe to|comments have to be|vuukle|subscription benefits|premium stories|older comments|^also read|^read more|^watch:|^listen:|^video:", re.I)

_ABBREVIATION = re.compile(r"(?:\b(?:Mr|Mrs|Ms|Dr|Prof|Sr|Jr|St|vs|No|Inc|Ltd|Co|Rs|Gen|Col|Sen|Rep)|\b[A-Z]|U\.S|U\.K|a\.m|p\.m)\.$")
_BOUNDARY = re.compile(r"(?<=[.!?])[\"”’)]*\s+(?=[\"“‘(]?[A-Z0-9])")


def split_sentences(text: str) -> list[str]:
    sentences = []
    for block in text.split("\n"):
        merged: list[str] = []
        for piece in _BOUNDARY.split(block.strip()):
            if merged and _ABBREVIATION.search(merged[-1]):
                merged[-1] += " " + piece
            else:
                merged.append(piece)
        sentences += [s.strip() for s in merged if 30 <= len(s.strip()) <= 500 and len(s.split()) >= 5 and not _CHROME.search(s.strip())]
    return sentences


# ---------------------------------------------------------------- choosing the sentences
_STOP = set("a an the and or but if then of to in on at by for with from as is are was were be been being it its this that these those "
            "he she they we you i his her their our your not no also has have had will would can could may might do does did said says "
            "say after before over under about into than more most who which when what where while".split())


def _tokens(sentence: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9']+", sentence.lower()) if w not in _STOP and len(w) > 2]


def rank(sentences: list[str]) -> tuple[np.ndarray, np.ndarray]:
    """A score for each sentence and the similarity between sentences."""
    n = len(sentences)
    docs = [_tokens(s) for s in sentences]
    vocabulary: dict[str, int] = {}
    for doc in docs:
        for word in doc:
            vocabulary.setdefault(word, len(vocabulary))
    if not vocabulary:
        return np.ones(n), np.zeros((n, n))
    counts = np.zeros((n, len(vocabulary)))
    for i, doc in enumerate(docs):
        for word in doc:
            counts[i, vocabulary[word]] += 1
    idf = np.log((1 + n) / (1 + (counts > 0).sum(axis=0))) + 1
    vectors = counts * idf
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    vectors = vectors / np.where(norms == 0, 1, norms)
    similarity = vectors @ vectors.T
    np.fill_diagonal(similarity, 0)

    totals = similarity.sum(axis=1, keepdims=True)
    transition = similarity / np.where(totals == 0, 1, totals)
    scores = np.full(n, 1 / n)
    for _ in range(50):  # TextRank: sentences that are similar to many others matter more
        scores = 0.15 / n + 0.85 * transition.T @ scores
    lead_bonus = 1 + 0.8 / (1 + np.arange(n))
    return scores * lead_bonus, similarity


def summarize_text(text: str, count: int = 3, max_similarity: float = 0.5) -> list[str]:
    sentences = split_sentences(text)[:MAX_SENTENCES]
    if len(sentences) <= count:
        return sentences
    scores, similarity = rank(sentences)
    chosen: list[int] = []
    for index in np.argsort(-scores):
        if all(similarity[index, other] < max_similarity for other in chosen):  # skip repeats of what we already picked
            chosen.append(int(index))
        if len(chosen) == count:
            break
    return [sentences[i] for i in sorted(chosen)]


# ---------------------------------------------------------------- the public function
def summarize_article(url: str, title: str = "", description: str = "", count: int = 3) -> dict:
    """Summary, mood and reading time for one article.

    If the page cannot be read (paywall, blocked, offline) the summary falls back to the
    short description that came with the headline, and "basedOn" says so.
    """
    text = ""
    try:
        text = extract_text(fetch_html(url))
    except (UnsafeUrl, requests.RequestException, ValueError):
        pass

    if len(text) > 500 and len(split_sentences(text)) >= 4:
        summary, based_on = summarize_text(text, count), "article"
        minutes = max(1, math.ceil(len(text.split()) / WORDS_PER_MINUTE))
    else:
        summary, based_on, minutes = split_sentences(clean_text(description)) or ([clean_text(description)] if description else []), "preview", None

    return {
        "summary": summary,
        "basedOn": based_on,
        "readMinutes": minutes,
        "mood": mood_info(mood_score(title, " ".join(summary))),
    }
