"""
Student performance scoring: combines NLP signals, predicted level, and optional voice confidence.
All subscores are on a 0–100 scale; overall is a weighted composite with a letter band.
"""
from __future__ import annotations

from textblob import TextBlob


def _word_count(text: str) -> int:
    return len(TextBlob(text).words)


def grammar_subscore(grammar_errors: int, words: int) -> float:
    """Higher when fewer grammar issues relative to length."""
    if words <= 0:
        return 55.0
    errors_per_100 = (grammar_errors / words) * 100.0
    # Steep enough to matter, capped 0–100
    raw = 100.0 - errors_per_100 * 12.0
    return max(0.0, min(100.0, raw))


def vocabulary_subscore(vocab_ratio: float) -> float:
    """Maps unique/total word ratio to 0–100."""
    return max(0.0, min(100.0, float(vocab_ratio) * 100.0))


def sentiment_subscore(sentiment: str) -> float:
    mapping = {"Positive": 90.0, "Neutral": 72.0, "Negative": 48.0}
    return mapping.get(sentiment, 65.0)


def level_subscore(level: str) -> float:
    mapping = {
        "Beginner": 52.0,
        "Intermediate": 74.0,
        "Advanced": 93.0,
        "Unknown": 58.0,
    }
    return mapping.get(level, 58.0)


def letter_band(overall: float) -> str:
    if overall >= 90:
        return "A"
    if overall >= 80:
        return "B"
    if overall >= 70:
        return "C"
    if overall >= 60:
        return "D"
    return "F"


def performance_tier(overall: float) -> str:
    if overall >= 85:
        return "Excellent"
    if overall >= 70:
        return "Good"
    if overall >= 55:
        return "Developing"
    if overall >= 40:
        return "Needs support"
    return "At risk"


def compute_performance_scores(
    text: str,
    analysis: dict,
    level: str,
    voice_combined_0_100: float | None,
) -> dict:
    """
    Returns subscores, overall, letter band, tier, and weights used.

    voice_combined_0_100: optional 0–100 from voice/STT + linguistic confidence;
                          omit (None) when the sample was not from voice or voice metrics unavailable.
    """
    words = _word_count(text)

    g = grammar_subscore(int(analysis["grammar_errors"]), words)
    v = vocabulary_subscore(float(analysis["vocab_score"]))
    s = sentiment_subscore(str(analysis["sentiment"]))
    lv = level_subscore(str(level))

    if voice_combined_0_100 is not None:
        voice = max(0.0, min(100.0, float(voice_combined_0_100)))
        w_grammar, w_vocab, w_sent, w_level, w_voice = 0.22, 0.22, 0.13, 0.28, 0.15
        overall = w_grammar * g + w_vocab * v + w_sent * s + w_level * lv + w_voice * voice
        used_voice = True
    else:
        w_grammar, w_vocab, w_sent, w_level = 0.28, 0.27, 0.15, 0.30
        overall = w_grammar * g + w_vocab * v + w_sent * s + w_level * lv
        voice = None
        used_voice = False

    overall = round(max(0.0, min(100.0, overall)), 1)

    return {
        "subscores": {
            "grammar_quality": round(g, 1),
            "vocabulary_richness": round(v, 1),
            "sentiment_tone": round(s, 1),
            "level_estimate": round(lv, 1),
            "voice_confidence": round(voice, 1) if voice is not None else None,
        },
        "overall_0_100": overall,
        "letter": letter_band(overall),
        "tier": performance_tier(overall),
        "word_count": words,
        "voice_included": used_voice,
    }
