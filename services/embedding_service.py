import json
import os

from flask import current_app

from core.embedding_generator import EmbeddingGenerator


class EmbeddingService:

    @staticmethod
    def create_embeddings(pdf_filename):

        chunk_file = os.path.join(
            current_app.config["PROCESSED_DATA_FOLDER"],
            "chunks",
            f"{pdf_filename}.json"
        )

        with open(
            chunk_file,
            "r",
            encoding="utf-8"
        ) as file:

            chunks = json.load(file)

        embeddings = []

        total = len(chunks)

        for index, chunk in enumerate(chunks, start=1):

            print(f"Embedding {index}/{total}")

            vector = EmbeddingGenerator.generate(
                chunk["text"]
            )

            embeddings.append({

                "id": chunk["id"],

                "page": chunk["page"],

                "text": chunk["text"],

                "embedding": vector

            })

        output = os.path.join(
            current_app.config["EMBEDDINGS_FOLDER"],
            f"{pdf_filename}.json"
        )

        with open(
            output,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                embeddings,
                file,
                ensure_ascii=False
            )