from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import os
from services.rag import create_chunks
from services.pdf import extract_pdf
from config import UPLOAD_FOLDER, ALLOWED_EXTENSIONS
from services.ollama import embed_chunks
from services.vector_store import VectorStore
from services.chunkers.chunk_manager import ChunkManager
upload_bp = Blueprint("upload", __name__)
def allowed_file(filename):
    """
    Check whether uploaded file is a PDF.
    """
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )
@upload_bp.route("/upload", methods=["POST"])
def upload_pdf():
    if "pdf" not in request.files:
        return jsonify({
            "success": False,
            "message": "No file selected."
        }), 400
    file = request.files["pdf"]
    document_type = request.form.get(
    "document_type",
    "other")
    if file.filename == "":
        return jsonify({
            "success": False,
            "message": "Please select a PDF."
        }), 400
    if not allowed_file(file.filename):
        return jsonify({
            "success": False,
            "message": "Only PDF files are allowed."
        }), 400
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)
    # Extract PDF
    pdf_data = extract_pdf(filepath)
    manager = ChunkManager()
    chunks = manager.create_chunks(
        pdf_data["text"],
        document_type
    )
    embedded_chunks = embed_chunks(chunks)
    store = VectorStore()
    store.build(embedded_chunks)
    store.save(filename)
    return jsonify({
    "success": True,
    "message": "PDF processed successfully.",
    "filename": filename,
    "pages": pdf_data["pages"],
    "size": pdf_data["size"],
    "characters": len(pdf_data["text"]),
    "chunks": len(chunks),
    "embeddings": len(embedded_chunks),
    "document_type": document_type,
    "vector_store": True
})