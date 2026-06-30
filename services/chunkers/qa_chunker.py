import re
class QAChunker:
    """
    Split Question-Answer PDFs into one chunk per question.
    """
    def create_chunks(self, text):
        text = re.sub(r"\s+", " ", text).strip()
        pattern = r"(\d+)\.\s*(.*?)\s*—\s*(.*?)(?=\d+\.|$)"
        matches = re.findall(
            pattern,
            text,
            flags=re.DOTALL
        )
        chunks = []
        for index, (_, question, answer) in enumerate(matches, start=1):
            question = question.strip()
            answer = answer.strip()
            chunk_text = (
                f"Question: {question}\n"
                f"Answer: {answer}"
            )
            chunks.append({
                "id": index,
                "text": chunk_text,
                "word_count": len(chunk_text.split()),
                "type": "qa",
                "page": 1
            })
        return chunks