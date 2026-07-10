import json
import os

import faiss

from flask import current_app

from core.vector_store import VectorStore


class VectorService:

    @staticmethod
    def build_index(pdf_filename):

        embedding_file = os.path.join(
            current_app.config["EMBEDDINGS_FOLDER"],
            f"{pdf_filename}.json"
        )

        with open(
            embedding_file,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        vectors = []

        for item in data:

            vectors.append(item["embedding"])

        index = VectorStore.build(vectors)

        output = os.path.join(
            current_app.config["INDEX_FOLDER"],
            f"{pdf_filename}.faiss"
        )

        faiss.write_index(
            index,
            output
        )