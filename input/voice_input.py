from dataclasses import dataclass

import speech_recognition as sr


@dataclass(frozen=True)
class VoiceCaptureResult:
    """Transcript plus recognizer confidence (0–1; may default to ~0.5 if API omits it)."""

    text: str
    stt_confidence: float


def capture_voice(phrase_time_limit: float | None = 15) -> VoiceCaptureResult:
    """
    Record from the default microphone and transcribe with Google Speech Recognition.

    phrase_time_limit: seconds before end of phrase detection (None = no limit).
    """
    r = sr.Recognizer()
    r.dynamic_energy_threshold = True

    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.4)
        audio = r.listen(source, phrase_time_limit=phrase_time_limit)

    text, confidence = r.recognize_google(audio, with_confidence=True)
    return VoiceCaptureResult(text=(text or "").strip(), stt_confidence=float(confidence))


def voice_to_text(phrase_time_limit: float | None = 15) -> str:
    """Backward-compatible helper: transcript only."""
    return capture_voice(phrase_time_limit=phrase_time_limit).text
