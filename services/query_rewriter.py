FOLLOW_UP_WORDS = [
    "it",
    "this",
    "that",
    "example",
    "examples",
    "advantage",
    "advantages",
    "benefit",
    "benefits",
    "application",
    "applications",
    "use",
    "uses",
    "detail",
    "details",
    "more",
    "why",
    "how",
    "explain",
    "describe",
    "elaborate"
]


def rewrite_query(question, topic):
    if not topic:
        return question

    lower = question.lower()

    if any(word in lower for word in FOLLOW_UP_WORDS):
        return f"{topic} {question}"

    return question