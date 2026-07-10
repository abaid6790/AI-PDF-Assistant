class ContextBuilder:
    """
    Builds clean context for Gemini.
    """

    @staticmethod
    def build(results, max_characters):

        context = ""

        for item in results:

            section = f"""

==============================
Page {item['page']}
Similarity: {item['score']:.3f}
==============================

{item['text']}

"""

            if len(context) + len(section) > max_characters:
                break

            context += section

        return context.strip()