import fitz


class PDFLoader:
    """
    Extract PDF text page by page.
    """

    @staticmethod
    def extract_pages(pdf_path):

        document = fitz.open(pdf_path)

        pages = []

        for page_number, page in enumerate(document, start=1):

            pages.append(
                {
                    "page": page_number,
                    "text": page.get_text()
                }
            )

        document.close()

        return pages