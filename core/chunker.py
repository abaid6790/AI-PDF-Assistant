class TextChunker:
    """
    Split each page into overlapping chunks while preserving metadata.
    """

    @staticmethod
    def split_pages(
        pages,
        chunk_size,
        overlap
    ):

        chunks = []

        chunk_id = 0

        for page in pages:

            text = page["text"]

            start = 0

            while start < len(text):

                end = start + chunk_size

                chunk = text[start:end]

                chunks.append({

                    "id": chunk_id,

                    "page": page["page"],

                    "start_char": start,

                    "end_char": min(end, len(text)),

                    "length": len(chunk),

                    "text": chunk

                })

                chunk_id += 1

                start += chunk_size - overlap

        return chunks