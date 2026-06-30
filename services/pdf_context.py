import os
from services.pdf import extract_pdf
from config import UPLOAD_FOLDER
def get_pdf_context(filename):
    """
    Returns useful PDF information.
    """
    filepath = os.path.join(
        UPLOAD_FOLDER,
        filename
    )
    pdf = extract_pdf(filepath)
    return {
        "filename": filename,
        "pages": pdf["pages"],
        "size": pdf["size"],
        "metadata": pdf["metadata"]
    }