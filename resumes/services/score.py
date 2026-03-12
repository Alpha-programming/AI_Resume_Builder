import re

KEYWORDS = [
    "python",
    "django",
    "api",
    "docker",
    "sql",
    "aws",
    "git",
    "javascript"
]

def calculate_resume_score(text):

    score = 0
    found_keywords = []

    text = text.lower()

    for keyword in KEYWORDS:
        if keyword in text:
            score += 10
            found_keywords.append(keyword)

    score = min(score, 100)

    missing = [k for k in KEYWORDS if k not in found_keywords]

    return {
        "score": score,
        "missing": missing
    }