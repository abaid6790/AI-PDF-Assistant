import os
import uuid
from werkzeug.utils import secure_filename
class PDFService:
    @staticmethod
    def allowed_file(filename, allowed_extensions):
        return (
            "." in filename and
            filename.rsplit(".", 1)[1].lower() in allowed_extensions
        )
    @staticmethod
    def save_pdf(file, upload_folder):
        extension = file.filename.rsplit(".", 1)[1].lower()
        unique_filename = f"{uuid.uuid4().hex}.{extension}"
        filepath = os.path.join(upload_folder, unique_filename)
        file.save(filepath)
        return unique_filename, filepath