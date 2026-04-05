import speech_recognition as sr

def voice_to_text():
    r = sr.Recognizer()

    with sr.Microphone() as source:
        print("Speak...")
        audio = r.listen(source)

    text = r.recognize_google(audio)
    return text