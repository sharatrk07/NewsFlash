"""Mood score from 1 (sad) to 10 (happy) for a piece of news text.

This is a word-based estimate (VADER plus a small list of news-specific words), not a
judgement of how good or bad the news really is. Long texts are scored sentence by sentence
and averaged, so one strong word does not decide the whole story.
"""
import re

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

MOODS = {
    1: ("😭", "Heartbreaking"),
    2: ("😢", "Very sad"),
    3: ("😟", "Gloomy"),
    4: ("😕", "Tense"),
    5: ("😐", "Just the facts"),
    6: ("🙂", "Pleasant"),
    7: ("😊", "Good news"),
    8: ("😄", "Great news"),
    9: ("😁", "Feel-good"),
    10: ("🤩", "Pure joy"),
}

# Words that carry a strong feeling in news but are missing or mild in the standard list.
NEWS_WORDS = {
    # sad, scary or serious
    "killed": -3.4, "kills": -3.2, "dead": -3.0, "dies": -3.0, "died": -2.8, "death": -3.0, "deaths": -3.0,
    "murder": -3.4, "murdered": -3.4, "shot": -2.2, "shooting": -2.8, "attack": -2.6, "attacks": -2.6,
    "bomb": -3.0, "blast": -2.4, "explosion": -2.6, "crash": -2.4, "crashes": -2.4, "collapse": -2.4,
    "collapses": -2.4, "fire": -1.2, "flood": -2.2, "floods": -2.2, "earthquake": -2.8, "outbreak": -2.4,
    "injured": -2.4, "wounded": -2.4, "arrested": -2.0, "arrest": -1.8, "scam": -2.6, "fraud": -2.6,
    "war": -2.6, "conflict": -1.8, "sanctions": -1.6, "layoffs": -2.4, "slump": -2.0, "plunge": -2.2,
    "plunges": -2.2, "selloff": -1.8, "crisis": -2.6, "threat": -1.8, "drought": -2.0, "accused": -1.8,
    "hospitalised": -2.2, "hospitalized": -2.2, "tragedy": -3.2, "tragic": -3.0, "defeat": -2.0,
    "dip": -1.2, "dips": -1.2, "falls": -1.4, "worst": -2.4, "outcry": -1.6, "unrest": -2.2, "heartbreaking": -3.2,
    # happy or hopeful
    "wins": 2.6, "win": 2.4, "won": 2.2, "victory": 2.8, "champion": 2.6, "champions": 2.6, "medal": 2.0,
    "record": 1.4, "breakthrough": 2.8, "cure": 2.4, "rescued": 2.2, "success": 2.6, "successful": 2.6,
    "successfully": 2.4, "boost": 2.0, "rally": 1.6, "growth": 1.8, "gains": 1.8, "approves": 1.4,
    "approved": 1.4, "celebrates": 2.4, "celebrate": 2.4, "festival": 1.8, "reunites": 2.2, "reunion": 2.0,
    "wedding": 1.8, "giveaway": 2.0, "discovers": 1.8, "discovery": 1.8, "free": 0.3, "joint": 0.4,
}

# Titles of games, films and brands whose words sound dark but are not about anything sad.
NEUTRAL_PHRASES = [
    "resident evil", "evil dead", "dead space", "dead island", "dead rising", "dying light", "death stranding",
    "killer instinct", "mortal kombat", "god of war", "call of duty", "grand theft auto", "dead by daylight",
]
_NEUTRAL = re.compile("|".join(re.escape(p) for p in NEUTRAL_PHRASES), re.IGNORECASE)

_analyzer = SentimentIntensityAnalyzer()
_analyzer.lexicon.update(NEWS_WORDS)

_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def _is_title_case(text: str) -> bool:
    words = [w for w in text.split() if w[:1].isalpha()]
    return bool(words) and sum(w[0].isupper() for w in words) / len(words) > 0.6


def scrub(text: str) -> str:
    """Drop capitalised names in the middle of a sentence, so "Resident Evil" is not read as evil.

    Headlines written in Title Case are left alone, because every word starts with a capital.
    """
    text = _NEUTRAL.sub("", text)
    if _is_title_case(text):
        return text
    kept = []
    for sentence in _SENTENCE_END.split(text):
        words = sentence.split()
        kept.append(" ".join(w for i, w in enumerate(words) if i == 0 or not (w[0].isupper() and not w.isupper())))
    return " ".join(kept)


def sentiment(text: str) -> float:
    """Average sentiment of the text, from -1 (very negative) to 1 (very positive)."""
    sentences = [s for s in _SENTENCE_END.split(scrub(text.strip())) if s.strip()]
    if not sentences:
        return 0.0
    return sum(_analyzer.polarity_scores(s)["compound"] for s in sentences) / len(sentences)


def score_from_sentiment(value: float) -> int:
    # Averages of several sentences sit close to zero, so stretch them before mapping to 1..10.
    stretched = max(-1.0, min(1.0, value * 1.25))
    return max(1, min(10, round(5 + 5 * stretched)))


def mood_score(*texts: str) -> int:
    parts = [t for t in texts if t and t.strip()]
    if not parts:
        return 5
    return score_from_sentiment(sum(sentiment(t) for t in parts) / len(parts))


def mood_info(score: int) -> dict:
    score = max(1, min(10, int(score)))
    emoji, label = MOODS[score]
    return {"score": score, "emoji": emoji, "label": label}
