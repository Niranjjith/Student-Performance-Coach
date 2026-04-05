"""
Student Performance Coach — desktop UI with voice visualizer and user guide.
"""
from __future__ import annotations

import math
import threading
import tkinter as tk

import customtkinter as ctk

from input.voice_input import capture_voice
from ml_model.predict_level import predict_level
from nlp.text_analysis import analyze_text
from nlp.voice_confidence import combine_voice_confidence, linguistic_delivery_score
from recommendation.recommendation_engine import generate_recommendation
from scoring.performance_score import compute_performance_scores

# Appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

ACCENT = "#1f6aa5"
MUTED = "#8a9ba8"
BG_CANVAS = "#1a1d24"


class VoiceVisualizer:
    """Animated bar visualizer shown while the microphone is active."""

    def __init__(self, canvas: tk.Canvas, bar_count: int = 14) -> None:
        self.canvas = canvas
        self.bar_count = bar_count
        self._bars: list[int] = []
        self._active = False
        self._tick_id: str | None = None
        self._phase = 0.0
        w = int(canvas.cget("width"))
        h = int(canvas.cget("height"))
        margin = 8
        gap = 4
        bar_w = max(3, (w - 2 * margin - (bar_count - 1) * gap) // bar_count)
        x0 = margin
        for i in range(bar_count):
            x1 = x0 + i * (bar_w + gap)
            bid = canvas.create_rectangle(
                x1, h // 2, x1 + bar_w, h // 2, fill=ACCENT, outline="", width=0
            )
            self._bars.append(bid)

    def start(self) -> None:
        self._active = True
        self._phase = 0.0
        self._tick()

    def stop(self) -> None:
        self._active = False
        if self._tick_id is not None:
            self.canvas.after_cancel(self._tick_id)
            self._tick_id = None
        h = int(self.canvas.cget("height"))
        for bid in self._bars:
            coords = self.canvas.coords(bid)
            x1, _, x2, _ = coords
            self.canvas.coords(bid, x1, h // 2, x2, h // 2)

    def _tick(self) -> None:
        if not self._active:
            return
        h = int(self.canvas.cget("height"))
        mid = h // 2
        max_half = (h // 2) - 6
        self._phase += 0.35
        for i, bid in enumerate(self._bars):
            wave = math.sin(self._phase + i * 0.45) * 0.55 + math.sin(self._phase * 1.3 + i * 0.2) * 0.35
            amp = max(0.15, min(1.0, 0.5 + wave))
            half = int(max_half * amp)
            coords = self.canvas.coords(bid)
            x1, _, x2, _ = coords
            self.canvas.coords(bid, x1, mid - half, x2, mid + half)
        self._tick_id = self.canvas.after(60, self._tick)


USER_GUIDE_MARKDOWN = """
## Welcome

Student Performance Coach analyzes your English writing or speech transcript and estimates your **CEFR-style level** (from the trained model), plus vocabulary diversity, grammar issue count, sentiment, a **performance scoring** breakdown, **voice confidence** (after microphone capture), and tailored recommendations.

---

## Quick start

1. **Train the model once** (from the project root): `python ml_model/train_model.py`
2. **Launch the app**: `python app.py`
3. Type or paste text — or use **Voice input** — then click **Analyze**.

---

## Text analysis

- Use the large text area for a **paragraph or short essay** (more text gives more stable vocabulary and sentiment signals).
- Click **Analyze** to refresh results for the current text.

---

## Voice input

- Click **Start voice input** and wait until the status shows **Listening…**
- Speak clearly in **English**. Background noise may reduce accuracy.
- When you pause, recognition completes and transcribed text appears in the text area. You can edit it before analyzing.
- If nothing is captured, check: microphone permissions (Windows **Settings → Privacy → Microphone**), default input device, and that **PyAudio** is installed correctly.
- The **wave animation** only indicates that the app is listening; it is not a volume meter.

---

## Understanding your results

| Output | Meaning |
|--------|---------|
| **English level** | Label from your trained classifier (`Beginner` / `Intermediate` / `Advanced`, etc.). If you see **Unknown**, train the model first. |
| **Vocabulary score** | Unique words ÷ total words (higher = more varied vocabulary in this sample). |
| **Grammar errors** | Count of issues reported by LanguageTool for this text. |
| **Sentiment** | Positive / Neutral / Negative from TextBlob polarity. |
| **Recommendations** | Rule-based suggestions combining NLP signals, scores, and predicted level. |
| **Performance score** | Weighted 0–100 from grammar quality, vocabulary, sentiment, level — plus voice when your text still matches the last voice transcript. |
| **Voice confidence** | After **Start voice input**, combines Google STT confidence with a transcript check for hedging/filler words. **High / Medium / Low** labels guide delivery practice. |

---

## Tips for best results

- Write or speak **naturally**; very short snippets may skew scores.
- After voice capture, **fix obvious transcription errors** before analyzing.
- The grammar tool may download dependencies on **first run**; allow a minute if the first analysis is slow.

---

## Privacy

Voice is sent to **Google Speech Recognition** when you use voice input (see `speech_recognition`). Text analysis uses local libraries where possible; LanguageTool may use configured rules locally depending on your setup.
"""


def launch_app() -> None:
    root = ctk.CTk()
    root.title("Student Performance Coach")
    root.geometry("1040x720")
    root.minsize(880, 600)

    root.grid_columnconfigure(0, weight=1)
    root.grid_rowconfigure(1, weight=1)

    # Header
    header = ctk.CTkFrame(root, fg_color="transparent")
    header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 8))
    header.grid_columnconfigure(0, weight=1)

    title = ctk.CTkLabel(
        header,
        text="Student Performance Coach",
        font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
    )
    title.grid(row=0, column=0, sticky="w")

    subtitle = ctk.CTkLabel(
        header,
        text="Performance scoring, voice confidence, level & NLP — with microphone capture",
        font=ctk.CTkFont(family="Segoe UI", size=14),
        text_color=MUTED,
    )
    subtitle.grid(row=1, column=0, sticky="w", pady=(4, 0))

    tabview = ctk.CTkTabview(root)
    tabview.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 20))
    tabview.add("Analyze")
    tabview.add("User guide")

    analyze_tab = tabview.tab("Analyze")
    analyze_tab.grid_columnconfigure(0, weight=1)
    analyze_tab.grid_rowconfigure(1, weight=2)
    analyze_tab.grid_rowconfigure(4, weight=1)

    input_label = ctk.CTkLabel(
        analyze_tab, text="Your text", font=ctk.CTkFont(size=15, weight="bold")
    )
    input_label.grid(row=0, column=0, sticky="w", pady=(0, 6))

    text_box = ctk.CTkTextbox(
        analyze_tab,
        font=ctk.CTkFont(family="Consolas", size=14),
        wrap="word",
        corner_radius=10,
    )
    text_box.grid(row=1, column=0, sticky="nsew", pady=(0, 12))
    text_box.insert("1.0", "Type or paste your English text here, or use voice input below.")

    voice_row = ctk.CTkFrame(analyze_tab, fg_color="transparent")
    voice_row.grid(row=2, column=0, sticky="ew", pady=(0, 10))
    voice_row.grid_columnconfigure(1, weight=1)

    viz_canvas = tk.Canvas(
        voice_row,
        width=280,
        height=56,
        bg=BG_CANVAS,
        highlightthickness=1,
        highlightbackground="#2b3038",
    )
    viz_canvas.grid(row=0, column=0, rowspan=2, padx=(0, 16), pady=4)
    visualizer = VoiceVisualizer(viz_canvas)

    voice_btn = ctk.CTkButton(
        voice_row,
        text="Start voice input",
        width=160,
        height=40,
        corner_radius=10,
        font=ctk.CTkFont(size=14, weight="bold"),
    )
    voice_btn.grid(row=0, column=1, sticky="w")

    analyze_btn = ctk.CTkButton(
        voice_row,
        text="Analyze",
        width=140,
        height=40,
        corner_radius=10,
        fg_color="#2d8f47",
        hover_color="#257a3d",
        font=ctk.CTkFont(size=14, weight="bold"),
    )
    analyze_btn.grid(row=0, column=2, padx=(12, 0), sticky="w")

    status_label = ctk.CTkLabel(
        voice_row,
        text="Ready — microphone idle",
        font=ctk.CTkFont(size=13),
        text_color=MUTED,
        anchor="w",
    )
    status_label.grid(row=1, column=1, columnspan=2, sticky="w", pady=(6, 0))

    out_label = ctk.CTkLabel(
        analyze_tab, text="Results", font=ctk.CTkFont(size=15, weight="bold")
    )
    out_label.grid(row=3, column=0, sticky="nw", pady=(8, 6))

    result_box = ctk.CTkTextbox(
        analyze_tab,
        font=ctk.CTkFont(family="Consolas", size=13),
        wrap="word",
        corner_radius=10,
        state="disabled",
    )
    result_box.grid(row=4, column=0, sticky="nsew", pady=(0, 0))

    guide_tab = tabview.tab("User guide")
    guide_tab.grid_columnconfigure(0, weight=1)
    guide_tab.grid_rowconfigure(0, weight=1)

    guide_text = ctk.CTkTextbox(
        guide_tab,
        font=ctk.CTkFont(family="Segoe UI", size=14),
        wrap="word",
        corner_radius=10,
    )
    guide_text.grid(row=0, column=0, sticky="nsew")
    guide_text.insert("1.0", USER_GUIDE_MARKDOWN.strip())
    guide_text.configure(state="disabled")

    voice_lock = threading.Lock()
    voice_busy = {"on": False}
    last_voice_text: str | None = None
    last_voice_bundle: dict | None = None

    def set_result_text(message: str) -> None:
        result_box.configure(state="normal")
        result_box.delete("1.0", "end")
        result_box.insert("1.0", message)
        result_box.configure(state="disabled")

    def analyze_text_input() -> None:
        text = text_box.get("1.0", "end").strip()
        if not text:
            set_result_text("Enter some text first, or use voice input to transcribe speech.")
            return
        try:
            result = analyze_text(text)
            level = predict_level(text)
        except Exception as exc:  # noqa: BLE001 — surface errors in UI
            set_result_text(f"Analysis failed:\n\n{exc!s}")
            return

        voice_for_overall: float | None = None
        voice_for_recommendations: dict | None = None
        if last_voice_bundle is not None and last_voice_text is not None:
            if text.strip() == last_voice_text.strip():
                voice_for_overall = float(last_voice_bundle["combined_0_100"])
                voice_for_recommendations = last_voice_bundle

        perf = compute_performance_scores(text, result, level, voice_for_overall)
        recommendation = generate_recommendation(
            result,
            level,
            performance=perf,
            voice_info=voice_for_recommendations,
        )

        subs = perf["subscores"]
        voice_block = ""
        if last_voice_bundle is not None:
            vb = last_voice_bundle
            voice_block = (
                "\n--- Voice confidence (last capture) ---\n"
                f"STT confidence: {vb['stt_percent']:.1f}%\n"
                f"Linguistic delivery (from transcript): {vb['linguistic_delivery_0_100']:.1f} / 100\n"
                f"Combined voice score: {vb['combined_0_100']:.1f} / 100  →  {vb['label']}\n"
            )
            if voice_for_overall is None:
                voice_block += (
                    "(Voice weight not applied to overall — text was edited after capture.)\n"
                )
            else:
                voice_block += "(Voice included in overall performance weights.)\n"

        out = (
            "=== Student performance score ===\n"
            f"Overall: {perf['overall_0_100']} / 100  |  Grade: {perf['letter']}  |  Tier: {perf['tier']}\n"
            f"Words analyzed: {perf['word_count']}\n\n"
            "Subscores (0–100):\n"
            f"  Grammar quality:      {subs['grammar_quality']}\n"
            f"  Vocabulary richness:  {subs['vocabulary_richness']}\n"
            f"  Sentiment tone:       {subs['sentiment_tone']}\n"
            f"  Level estimate:       {subs['level_estimate']}\n"
        )
        if subs["voice_confidence"] is not None:
            out += f"  Voice confidence:     {subs['voice_confidence']}\n"
        else:
            out += "  Voice confidence:     (not in overall — use voice input and keep text unchanged, or N/A)\n"

        out += (
            "\n--- NLP summary ---\n"
            f"English level (model): {level}\n"
            f"Vocabulary ratio: {result['vocab_score']:.2f}\n"
            f"Grammar issues: {result['grammar_errors']}\n"
            f"Sentiment: {result['sentiment']}\n"
            f"{voice_block}\n"
            f"Recommendations:\n{recommendation}\n"
        )
        set_result_text(out)

    def on_voice_finished(text: str | None, error: str | None, voice_bundle: dict | None) -> None:
        nonlocal last_voice_text, last_voice_bundle
        visualizer.stop()
        voice_btn.configure(state="normal", text="Start voice input")
        voice_busy["on"] = False
        if error:
            last_voice_bundle = None
            last_voice_text = None
            status_label.configure(text="Voice input failed — see results panel")
            set_result_text(f"Voice input error:\n\n{error}")
            return
        if text:
            last_voice_text = text.strip()
            last_voice_bundle = voice_bundle
            text_box.delete("1.0", "end")
            text_box.insert("1.0", text.strip())
            status_label.configure(
                text=f"Transcribed — voice: {voice_bundle['label']} confidence — click Analyze"
            )
            vb = voice_bundle
            set_result_text(
                "Transcription placed in the text area.\n\n"
                "--- Voice confidence (this capture) ---\n"
                f"STT confidence: {vb['stt_percent']:.1f}%\n"
                f"Linguistic delivery: {vb['linguistic_delivery_0_100']:.1f} / 100\n"
                f"Combined: {vb['combined_0_100']:.1f} / 100  →  {vb['label']}\n\n"
                "Click Analyze for full performance scoring (voice counts if you do not edit the text)."
            )
        else:
            last_voice_bundle = None
            last_voice_text = None
            status_label.configure(text="No speech recognized")
            set_result_text("No speech was recognized. Try again, speak clearly, and check your microphone.")

    def start_voice() -> None:
        with voice_lock:
            if voice_busy["on"]:
                return
            voice_busy["on"] = True

        voice_btn.configure(state="disabled", text="Listening…")
        status_label.configure(text="Listening… speak in English (animation shows activity)")
        visualizer.start()
        set_result_text("Listening for speech…\n\nThe waveform animation indicates the app is waiting for audio.")

        def worker() -> None:
            try:
                cap = capture_voice(phrase_time_limit=20)
                ling = linguistic_delivery_score(cap.text)
                vbundle = combine_voice_confidence(cap.stt_confidence, ling)
            except Exception as exc:  # noqa: BLE001
                root.after(0, lambda e=str(exc): on_voice_finished(None, e, None))
                return
            root.after(
                0,
                lambda t=cap.text, b=vbundle: on_voice_finished(t, None, b),
            )

        threading.Thread(target=worker, daemon=True).start()

    voice_btn.configure(command=start_voice)
    analyze_btn.configure(command=analyze_text_input)

    root.mainloop()
