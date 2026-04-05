def generate_recommendation(result, level, performance=None, voice_info=None):
    recommendations = []

    if result["grammar_errors"] > 2:
        recommendations.append("Practice grammar exercises.")

    if result["vocab_score"] < 0.5:
        recommendations.append("Improve vocabulary by reading articles.")

    if result["sentiment"] == "Negative":
        recommendations.append("Work on confidence while speaking.")

    if level == "Beginner":
        recommendations.append("Focus on basic sentence formation.")

    if level == "Intermediate":
        recommendations.append("Practice writing short essays.")

    if level == "Advanced":
        recommendations.append("Engage in debates and presentations.")

    if performance is not None:
        overall = performance.get("overall_0_100", 100)
        subs = performance.get("subscores", {})
        if overall < 55:
            recommendations.append(
                "Overall performance score is low — review grammar and vocabulary subscores and drill weakest areas."
            )
        elif subs.get("grammar_quality", 100) < 50:
            recommendations.append("Grammar quality subscore is weak — try short daily writing fixes with a checklist.")
        elif subs.get("vocabulary_richness", 100) < 45:
            recommendations.append("Vocabulary variety is low — note new words from readings and reuse them in sentences.")

    if voice_info is not None:
        label = voice_info.get("label")
        if label == "Low":
            recommendations.append(
                "Voice confidence is low — slow down, reduce fillers (um/uh), and use clear, direct statements."
            )
        elif label == "Medium" and voice_info.get("stt_confidence_0_1", 1.0) < 0.65:
            recommendations.append(
                "Speech recognition was uncertain — move closer to the mic and reduce background noise."
            )

    return "\n".join(recommendations)