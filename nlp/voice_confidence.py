"""
Voice confidence: combines speech-to-text confidence with transcript-based delivery signals.
STT confidence is 0–1 from the recognizer; linguistic score rewards clear, assertive phrasing.
"""
from __future__ import annotations

import re

# Hedging / uncertainty markers (lower oral confidence)
_HEDGING = re.compile(
    r"\b(i\s+think|i\s+guess|maybe|perhaps|probably|not\s+sure|"
    r"kind\s+of|sort\s+of|i\s+don'?t\s+know|i\s+might\s+be\s+wrong)\b",
    re.IGNORECASE,
)
# Typical fillers in spontaneous speech
_FILLERS = re.compile(r"\b(um|uh|er|ah|like|you\s+know)\b", re.IGNORECASE)


def linguistic_delivery_score(text: str) -> float:
    """
    0–100 score inferred from the transcript: fewer hedges/fillers → higher score.
    Short utterances return a neutral mid score.
    """
    words = text.split()
    n = len(words)
    if n < 4:
        return 68.0

    hedge_hits = len(_HEDGING.findall(text))
    filler_hits = len(_FILLERS.findall(text))
    # Penalties scale with density
    hedge_pen = min(35.0, hedge_hits * 10.0)
    filler_pen = min(30.0, filler_hits * 6.0)
    raw = 100.0 - hedge_pen - filler_pen
    return max(35.0, min(100.0, raw))


def combine_voice_confidence(stt_confidence_0_1: float, linguistic_0_100: float) -> dict:
    """
    Blend recognizer confidence with linguistic delivery.

    stt_confidence_0_1: from Google / recognizer (library may default to 0.5 if absent).
    """
    stt = max(0.0, min(1.0, float(stt_confidence_0_1)))
    ling = max(0.0, min(100.0, float(linguistic_0_100)))
    stt_pct = stt * 100.0
    # Recognizer weighted a bit higher than heuristic transcript cues
    combined = 0.62 * stt_pct + 0.38 * ling
    combined = max(0.0, min(100.0, combined))

    if combined >= 78:
        label = "High"
    elif combined >= 58:
        label = "Medium"
    else:
        label = "Low"

    return {
        "stt_confidence_0_1": stt,
        "stt_percent": round(stt_pct, 1),
        "linguistic_delivery_0_100": round(ling, 1),
        "combined_0_100": round(combined, 1),
        "label": label,
    }
