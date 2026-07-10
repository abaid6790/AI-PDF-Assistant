import json
import os

from flask import current_app

from core.chunker import TextChunker
from core.pdf_loader import PDFLoader
from core.text_cleaner import TextCleaner
from database.database import db
from services.embedding_service import EmbeddingService
from services.vector_service import VectorService
from core.document_classifier import DocumentClassifier

class PDFProcessor:
    """
    Complete PDF processing pipeline.
    """

    @staticmethod
    def process(pdf):

        pdf_path = os.path.join(
            current_app.config["UPLOAD_FOLDER"],
            pdf.filename
        )

        # -----------------------------
        # Extract pages
        # -----------------------------

        pages = PDFLoader.extract_pages(pdf_path)

        cleaned_pages = []

        combined_text = []

        # -----------------------------
        # Clean every page
        # -----------------------------

        for page in pages:

            cleaned = TextCleaner.clean(page["text"])

            cleaned_pages.append({

                "page": page["page"],

                "text": cleaned

            })

            combined_text.append(cleaned)

        # -----------------------------
        # Save extracted text
        # -----------------------------

        txt_filename = f"{pdf.filename}.txt"

        txt_path = os.path.join(
            current_app.config["EXTRACTED_TEXT_FOLDER"],
            txt_filename
        )

        with open(
            txt_path,
            "w",
            encoding="utf-8"
        ) as file:

            file.write("\n\n".join(combined_text))

        document_type = DocumentClassifier.detect(
            "\n".join(combined_text[:2])
        )
        print("=" * 50)
        print("Detected:", document_type)
        print("=" * 50)
        pdf.document_type = document_type
        # -----------------------------
        # Create chunks
        # -----------------------------

        chunks = TextChunker.split_pages(
            cleaned_pages,
            current_app.config["CHUNK_SIZE"],
            current_app.config["CHUNK_OVERLAP"]
        )

        # -----------------------------
        # Save chunks
        # -----------------------------

        chunks_folder = os.path.join(
            current_app.config["PROCESSED_DATA_FOLDER"],
            "chunks"
        )

        os.makedirs(chunks_folder, exist_ok=True)

        json_path = os.path.join(
            chunks_folder,
            f"{pdf.filename}.json"
        )

        with open(
            json_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                chunks,
                file,
                indent=4,
                ensure_ascii=False
            )

        # -----------------------------
        # Update database
        # -----------------------------
        EmbeddingService.create_embeddings(
            pdf.filename
        )
        VectorService.build_index(
            pdf.filename
        )
        pdf.page_count = len(cleaned_pages)
        pdf.text_file = txt_filename
        pdf.status = "Ready"

        db.session.commit()