import os

from flask import (
    Blueprint,
    request,
    redirect,
    url_for,
    flash,
    current_app
)
from services.pdf_processor import PDFProcessor
from database.crud import (
    create_pdf,
    create_chat_for_pdf
)

from services.pdf_service import PDFService

upload_bp = Blueprint(
    "upload",
    __name__
)


@upload_bp.route(
    "/upload",
    methods=["POST"]
)
def upload():

    if "pdf" not in request.files:
        flash("No file selected.")
        return redirect(url_for("home.home"))

    file = request.files["pdf"]

    if file.filename == "":
        flash("Please choose a PDF.")
        return redirect(url_for("home.home"))

    if not PDFService.allowed_file(
        file.filename,
        current_app.config["ALLOWED_EXTENSIONS"]
    ):
        flash("Only PDF files are allowed.")
        return redirect(url_for("home.home"))

    filename, filepath = PDFService.save_pdf(
        file,
        current_app.config["UPLOAD_FOLDER"]
    )

    pdf = create_pdf(
        filename=filename,
        original_name=file.filename,
        file_size=os.path.getsize(filepath)
    )

    chat = create_chat_for_pdf(pdf)
    PDFProcessor.process(pdf)
    return redirect(
        url_for(
            "chat.chat",
            chat_id=chat.id
        )
    )