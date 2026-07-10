class QuestionRewriter:

    FOLLOW_UP_WORDS = [

        "advantages",
        "disadvantages",
        "applications",
        "example",
        "examples",
        "real life example",
        "real-world example",
        "types",
        "benefits",
        "limitations",
        "uses",
        "future",
        "history",
        "who invented",
        "explain more",
        "explain simply",
        "definition",
        "working",
        "how it works"
    ]

    @staticmethod
    def rewrite(history, question):

        question = question.strip()

        lower = question.lower()

        # Normal question
        if len(question.split()) >= 4:
            return question

        # Follow-up question
        if lower in QuestionRewriter.FOLLOW_UP_WORDS:

            for message in reversed(history):

                if message.role == "user":

                    previous = message.content.strip()

                    return f"{question} of {previous}"

        return question