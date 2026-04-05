import speech_recognition as sr


def voice_to_text(phrase_time_limit: float | None = 15) -> str:
    """
    Capture speech from the default microphone and return transcribed text.

    phrase_time_limit: seconds of silence before ending the phrase (None = no limit).
    """
    r = sr.Recognizer()
    r.dynamic_energy_threshold = True

    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.4)
        audio = r.listen(source, phrase_time_limit=phrase_time_limit)

    return r.recognize_google(audio)
