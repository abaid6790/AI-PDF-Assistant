from services.chunkers.qa_chunker import QAChunker
from services.chunkers.book_chunker import BookChunker
from services.chunkers.article_chunker import ArticleChunker
from services.chunkers.custom_chunker import CustomChunker
class ChunkManager:
    def __init__(self):
        self.chunkers = {
            "qa": QAChunker(),
            "book": BookChunker(),
            "article": ArticleChunker(),
            "custom": CustomChunker()
        }
    def create_chunks(self, pdf_data, document_type):
        if isinstance(pdf_data, dict):
            text = pdf_data["text"]
        else:
            text = pdf_data
        chunker = self.chunkers.get(
            document_type,
            self.chunkers["custom"]
        )
        print(f"\nUsing {document_type.upper()} Chunker\n")
        return chunker.create_chunks(text)