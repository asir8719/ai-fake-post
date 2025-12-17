def analyze_text(text):
    """
    Very basic NLP logic (temporary)
    """

    word_count = len(text.split())

    if word_count < 30:
        return {
            "label": "Unclear",
            "reason": "Text too short for analysis"
        }

    # Dummy AI-like logic
    ai_words = ["generated", "AI", "model", "language", "algorithm"]

    ai_score = sum(word.lower() in text.lower() for word in ai_words)

    if ai_score >= 2:
        return {
            "label": "Likely AI Generated",
            "reason": "AI-related patterns detected"
        }

    return {
        "label": "Likely Human Written",
        "reason": "Natural writing pattern detected"
    }
