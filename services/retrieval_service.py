import json
import os

import faiss

from flask import current_app

from core.embedding_generator import EmbeddingGenerator
from core.retriever import Retriever


class RetrievalService:

    @staticmethod
    def retrieve(pdf_filename, question):

        # Load FAISS

        index_path = os.path.join(
            current_app.config["INDEX_FOLDER"],
            f"{pdf_filename}.faiss"
        )

        if not os.path.exists(index_path):
            raise FileNotFoundError(
                f"FAISS index not found for {pdf_filename}. "
                "Please reprocess this PDF."
            )

        index = faiss.read_index(index_path)
        # Load chunk metadata

        chunk_path = os.path.join(
            current_app.config["PROCESSED_DATA_FOLDER"],
            "chunks",
            f"{pdf_filename}.json"
        )

        with open(
            chunk_path,
            "r",
            encoding="utf-8"
        ) as file:

            chunks = json.load(file)

        # Embed question

        query_embedding = EmbeddingGenerator.generate(
            question
        )

        # Search

        distances, indices = Retriever.search(
            index,
            query_embedding,
            current_app.config["TOP_K_RESULTS"]
        )

        results = []

        for distance, idx in zip(distances, indices):

            if idx == -1:
                continue

            chunk = chunks[idx]

            results.append({

                "score": float(distance),

                "page": chunk["page"],

                "text": chunk["text"],

                "id": chunk["id"]

            })

        return results