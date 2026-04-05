# Student Performance Coach

A desktop Python application that evaluates English text (typed or transcribed from speech). It estimates an **English level** using a small trained classifier, reports **vocabulary diversity**, **grammar issue count**, **sentiment**, runs a **student performance scoring** system (0–100 with grade band), detects **voice confidence** after speech capture (STT confidence plus transcript delivery cues), and generates **coaching recommendations**.

---

## Features

- **Modern desktop UI** built with [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter): dark theme, clear typography, and responsive layout.
- **Voice input** via the default microphone, using Google Speech Recognition (requires network).
- **Listening animation**: a bar visualizer runs while the app is waiting for speech (activity indicator, not a calibrated volume meter).
- **In-app User guide** tab with step-by-step instructions, result explanations, and troubleshooting hints.
- **Multiline text editor** for paragraphs or short essays before analysis.
- **Performance scoring**: weighted subscores (grammar, vocabulary, sentiment, predicted level, and optionally voice) with an overall 0–100 score, letter **A–F**, and a plain-language **tier** (e.g. Good / Developing).
- **Voice confidence**: after each capture, shows Google **STT confidence** (0–100%), a **linguistic delivery** score from the transcript (hedging/filler penalties), a **combined** score, and a **High / Medium / Low** label. If you **Analyze** without changing the transcript, the combined voice score is included in the overall performance weights.

---

## Screenshot — sample results

Example of the **Analyze** tab after **Analyze** is run: performance score (overall, grade, tier, subscores), NLP summary, voice confidence from the last capture (when applicable), and recommendations.

![Student Performance Coach — sample analysis results](Screenshot/image%201.png)

---

## How it works (high level)

| Component | Role |
|-----------|------|
| `ml_model/train_model.py` | Trains a `CountVectorizer` + `MultinomialNB` model on `data/training_dataset.csv` and saves `ml_model/english_level_model.pkl`. |
| `ml_model/predict_level.py` | Loads the pickle and predicts a level label for the current text. |
| `nlp/text_analysis.py` | Orchestrates grammar (LanguageTool), vocabulary ratio (TextBlob), and sentiment (TextBlob). |
| `nlp/voice_confidence.py` | Merges recognizer confidence with transcript-based delivery scoring; assigns High/Medium/Low. |
| `scoring/performance_score.py` | Computes 0–100 subscores, weighted overall, letter grade, and tier. |
| `recommendation/recommendation_engine.py` | Builds recommendations from NLP outputs, level, performance scores, and voice signals. |
| `interface/gui.py` | Main window: text area, voice controls, visualizer, results, and user guide. |
| `input/voice_input.py` | Microphone capture, `capture_voice()` returning transcript + STT confidence (`with_confidence=True`). |

---

## Requirements

- **Python 3.10+** (the UI code uses `float | None` style type hints).
- **Microphone** access for voice input.
- **Internet** when using voice recognition (Google API) unless you replace the backend.
- **Java** may be required on first use of `language-tool-python` depending on your environment; the first grammar check can be slower while tools initialize.

---

## Installation

1. **Clone or copy** this project and open a terminal in the project root  
   `student-performance-coach/`.

2. **Create a virtual environment** (recommended):

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**:

   ```powershell
   pip install -r requirements.txt
   ```

### PyAudio on Windows

If `pip install pyaudio` fails, install a [wheel matching your Python version](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio) or use:

```powershell
pip install pipwin
pipwin install pyaudio
```

---

## First-time setup: train the model

The predictor needs `english_level_model.pkl`. Generate it once:

```powershell
python ml_model/train_model.py
```

You should see: `Model trained and saved successfully.`

If this file is missing, the UI will show **English level: Unknown** until you train.

---

## Run the application

From the project root (so imports like `nlp` and `ml_model` resolve):

```powershell
python app.py
```

---

## Using the interface

### Analyze tab

1. **Enter text** in the large box, or click **Start voice input**.
2. While listening, the **wave-style bars** animate to show the app is active; speak in **English**, clearly, with minimal background noise.
3. After transcription, the app shows **voice confidence** for that capture. **Edit** the text only if the recognizer misheard — if you change it, voice is still shown for reference but **no longer** counts toward the overall performance weight.
4. Click **Analyze** for **performance scoring** (overall + subscores), NLP summary, voice block (last capture), and recommendations.
5. Read outputs in the **Results** panel below.

### User guide tab

Open **User guide** for the same instructions, metric definitions, privacy notes, and tips inside the app.

### Status line

Under the buttons, the status line shows whether the microphone is idle, listening, or finished.

---

## Understanding the outputs

- **English level** — Class label from your training data (e.g. Beginner / Intermediate / Advanced). Quality depends on dataset size and labels.
- **Vocabulary score** — `unique words / total words` in the sample (higher often means more lexical variety in that snippet).
- **Grammar issues** — Number of matches from LanguageTool; not a school grade, but a useful relative signal.
- **Sentiment** — Positive / Neutral / Negative from TextBlob polarity.
- **Performance score** — **Overall** 0–100 from weighted subscores: grammar quality (vs. errors per word count), vocabulary richness (ratio × 100), sentiment tone mapping, and level-based alignment. With an unchanged **voice** transcript, **voice confidence** is added at 15% weight (other weights slightly reduced). **Letter** A–F and **tier** summarize the overall.
- **Voice confidence** — **STT** reflects the recognizer’s reported confidence (Google may omit it; the client library then assumes a mid value). **Linguistic delivery** penalizes frequent hedging (“I think”, “maybe”) and fillers (“um”, “uh”, “like”) in the transcript. **Combined** blends both; **High/Medium/Low** is for quick feedback, not clinical assessment.
- **Recommendations** — Rule-based suggestions combining NLP, scores, level, and voice label when applicable.

---

## Project layout

```text
student-performance-coach/
├── app.py                 # Entry point
├── requirements.txt
├── data/
│   └── training_dataset.csv
├── interface/
│   └── gui.py             # CustomTkinter UI + voice visualizer + guide
├── input/
│   └── voice_input.py
├── ml_model/
│   ├── train_model.py
│   ├── predict_level.py
│   └── english_level_model.pkl   # created after training
├── nlp/
│   ├── text_analysis.py
│   ├── voice_confidence.py
│   ├── grammar_check.py
│   ├── vocabulary_analysis.py
│   └── sentiment_analysis.py
├── scoring/
│   ├── __init__.py
│   └── performance_score.py
├── recommendation/
│   └── recommendation_engine.py
└── utils/
    └── helpers.py
```

---

## Troubleshooting

| Issue | What to try |
|--------|----------------|
| `No module named 'customtkinter'` | `pip install -r requirements.txt` |
| Microphone does nothing | Windows: **Settings → Privacy → Microphone** — allow desktop apps; set the correct default recording device. |
| `PyAudio` install errors | Use `pipwin` or a prebuilt wheel (see above). |
| Voice errors / `UnknownValueError` | Speak louder, reduce noise, shorten pauses, or increase effective capture time in code. |
| Level always **Unknown** | Run `python ml_model/train_model.py`. |
| First analysis very slow | LanguageTool / NLTK / model downloads on first run; wait once. |
| Grammar tool errors | Ensure Java is installed if your `language-tool-python` setup requires it. |

---

## Privacy and external services

- **Voice**: `speech_recognition` with `recognize_google` sends audio to Google’s speech API for transcription. Do not use for highly sensitive speech unless you change the recognizer.
- **Text**: TextBlob and LanguageTool processing are primarily local; verify `language-tool-python` configuration for your compliance needs.

---

## Extending the project

- Add more labeled rows to `data/training_dataset.csv`, then retrain.
- Swap `recognize_google` for another engine in `input/voice_input.py` for offline or enterprise use.
- Tune recommendation rules in `recommendation/recommendation_engine.py`.

---

## License

Add a `LICENSE` file if you distribute this project; none is included by default.
