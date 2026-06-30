import fitz
import os
def allowed_file(filename, allowed_extensions):
    """
    Check if the uploaded file has an allowed extension.
    """
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in allowed_extensions
    )
def extract_pdf(filepath):
    """
    Extract text and metadata from the PDF.
    """
    document = fitz.open(filepath)
    text = ""
    for page in document:
        page_text = page.get_text()
        if page_text:
            text += page_text + "\n"
    metadata = {
        "title": document.metadata.get("title", ""),
        "author": document.metadata.get("author", ""),
        "subject": document.metadata.get("subject", "")
    }
    pages = len(document)
    document.close()
    size = round(os.path.getsize(filepath) / (1024 * 1024), 2)
    return {
        "text": text.strip(),
        "pages": pages,
        "size": size,
        "metadata": metadata
    }
def get_pdf_info(filepath):
    """
    Return only PDF metadata.
    """
    data = extract_pdf(filepath)
    return {
        "pages": data["pages"],
        "size": data["size"],
        "metadata": data["metadata"]
    }