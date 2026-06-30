import re
class CustomChunker:
    def __init__(self, chunk_size=250):
        self.chunk_size = chunk_size
    def create_chunks(self, text):
        text = re.sub(r"\s+", " ", text).strip()
        words = text.split()
        chunks = []
        chunk_id = 1
        for i in range(0, len(words), self.chunk_size):
            chunk_words = words[i:i + self.chunk_size]
            chunk_text = " ".join(chunk_words)
            chunks.append({
                "id": chunk_id,
                "text": chunk_text,
                "word_count": len(chunk_words),
                "type": "custom",
                "page": 1
            })
            chunk_id += 1
        return chunks