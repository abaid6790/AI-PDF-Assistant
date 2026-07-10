import os
from dotenv import load_dotenv
load_dotenv()
class Config:
    """Application configuration."""
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads", "pdfs")
    TEMP_FOLDER = os.path.join(BASE_DIR, "uploads", "temp")
    EXTRACTED_TEXT_FOLDER = os.path.join(
        BASE_DIR,
        "data",
        "extracted"
    )
    PROCESSED_DATA_FOLDER = os.path.join(
        BASE_DIR,
        "data",
        "processed"
    )
    EMBEDDINGS_FOLDER = os.path.join(
        BASE_DIR,
        "data",
        "embeddings"
    )
    EMBEDDING_MODEL = "gemini-embedding-001"
    INDEX_FOLDER = os.path.join(
        BASE_DIR,
        "data",
        "indexes"
    )
    CHUNK_SIZE = 800
    CHUNK_OVERLAP = 150
    SQLALCHEMY_DATABASE_URI = "sqlite:///studymind.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024
    ALLOWED_EXTENSIONS = {"pdf"}
    # Retrieval Configuration
    TOP_K_RESULTS = 8
    SIMILARITY_THRESHOLD = 0.30
    MAX_CONTEXT_CHUNKS = 5
    MAX_CONTEXT_CHARACTERS = 12000