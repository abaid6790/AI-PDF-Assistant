import re


class TextCleaner:

    @staticmethod
    def clean(text: str) -> str:
        """
        Clean extracted PDF text.
        """

        text = text.replace("\x00", "")

        text = re.sub(r"\n{3,}", "\n\n", text)

        text = re.sub(r"[ \t]+", " ", text)

        text = re.sub(r"\s+\n", "\n", text)

        return text.strip()