def generate_recommendation(result, level):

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

    return "\n".join(recommendations)