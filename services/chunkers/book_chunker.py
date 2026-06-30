import re
class BookChunker:
    def __init__(self, chunk_size=300, overlap=50):
        self.chunk_size = chunk_size
        self.overlap = overlap
    def create_chunks(self, text):
        text = re.sub(r"\s+", " ", text).strip()
        words = text.split()
        chunks = []
        start = 0
        chunk_id = 1
        while start < len(words):
            end = start + self.chunk_size
            chunk_words = words[start:end]
            chunk_text = " ".join(chunk_words)
            chunks.append({
                "id": chunk_id,
                "text": chunk_text,
                "word_count": len(chunk_words),
                "type": "book",
                "page": 1
            })
            chunk_id += 1
            start += self.chunk_size - self.overlap
        return chunks