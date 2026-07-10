from flask import Blueprint

from database.models import PDF


test_bp = Blueprint(
    "test",
    __name__
)

@test_bp.route("/test/<int:pdf_id>")
def test(pdf_id):
    return f"PDF ID = {pdf_id}"

@test_bp.route("/test")
def list_pdfs():

    pdfs = PDF.query.all()

    output = ""

    for pdf in pdfs:

        output += f"""
ID: {pdf.id}

Original Name: {pdf.original_name}

Stored Filename: {pdf.filename}

Status: {pdf.status}

--------------------------------

"""

    return f"<pre>{output}</pre>"