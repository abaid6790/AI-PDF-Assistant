import re
class ArticleChunker:
    def create_chunks(self, text):
        paragraphs = re.split(r"\n\s*\n", text)
        chunks = []
        chunk_id = 1
        for paragraph in paragraphs:
            paragraph = re.sub(r"\s+", " ", paragraph).strip()
            if not paragraph:
                continue
            chunks.append({
                "id": chunk_id,
                "text": paragraph,
                "word_count": len(paragraph.split()),
                "type": "article",
                "page": 1
            })
            chunk_id += 1
        return chunks