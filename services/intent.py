import re

def detect_intent(question):

    q = question.lower().strip()

    if any(word in q for word in [
        "summary",
        "summarize",
        "summarise"
    ]):
        return "summary"

    if any(word in q for word in [
        "quiz",
        "mcq",
        "test me"
    ]):
        return "quiz"

    if any(word in q for word in [
        "compare",
        "difference",
        "vs",
        "versus"
    ]):
        return "comparison"

    if re.search(r"^what is\b", q):
        return "definition"

    if re.search(r"^define\b", q):
        return "definition"

    return "general"