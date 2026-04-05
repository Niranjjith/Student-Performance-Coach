import pickle
import os

MODEL_PATH = os.path.join(os.path.dirname(__file__), "english_level_model.pkl")

def predict_level(text):

    if not os.path.exists(MODEL_PATH):
        return "Unknown"

    vectorizer, model = pickle.load(open(MODEL_PATH, "rb"))

    vec = vectorizer.transform([text])
    prediction = model.predict(vec)

    return prediction[0]