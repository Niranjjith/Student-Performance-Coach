import tkinter as tk
from input.voice_input import voice_to_text
from nlp.text_analysis import analyze_text
from ml_model.predict_level import predict_level
from recommendation.recommendation_engine import generate_recommendation

def launch_app():

    def analyze_text_input():
        text = entry.get()

        if not text.strip():
            result_label.config(text="Enter text first.")
            return

        result = analyze_text(text)
        level = predict_level(text)
        recommendation = generate_recommendation(result, level)

        output = f"""
English Level: {level}

Vocabulary Score: {result['vocab_score']:.2f}
Grammar Errors: {result['grammar_errors']}
Sentiment: {result['sentiment']}

Recommendation:
{recommendation}
"""
        result_label.config(text=output)

    def analyze_voice():
        try:
            text = voice_to_text()
            entry.delete(0, tk.END)
            entry.insert(0, text)
        except Exception as e:
            result_label.config(text=str(e))

    root = tk.Tk()
    root.title("Student Performance Coach")
    root.geometry("600x400")

    title = tk.Label(root, text="Student Performance Coach", font=("Arial", 16))
    title.pack(pady=10)

    entry = tk.Entry(root, width=70)
    entry.pack(pady=10)

    btn_frame = tk.Frame(root)
    btn_frame.pack()

    voice_btn = tk.Button(btn_frame, text="Voice Input", command=analyze_voice)
    voice_btn.grid(row=0, column=0, padx=10)

    analyze_btn = tk.Button(btn_frame, text="Analyze", command=analyze_text_input)
    analyze_btn.grid(row=0, column=1, padx=10)

    result_label = tk.Label(root, text="", justify="left")
    result_label.pack(pady=20)

    root.mainloop()