import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle
import os

# Get project root directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(BASE_DIR, "data", "training_dataset.csv")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "english_level_model.pkl")

# Load dataset
data = pd.read_csv(DATA_PATH)

X = data["sentence"]
y = data["level"]

# Vectorize text
vectorizer = CountVectorizer()
X_vec = vectorizer.fit_transform(X)

# Train model
model = MultinomialNB()
model.fit(X_vec, y)

# Save model
with open(MODEL_PATH, "wb") as f:
    pickle.dump((vectorizer, model), f)

print("Model trained and saved successfully.")