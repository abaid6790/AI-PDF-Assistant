from google import genai
from flask import current_app
class EmbeddingGenerator:
    """
    Generates embeddings using Gemini.
    """
    @staticmethod
    def generate(text):
        client = genai.Client(
            api_key=current_app.config["GEMINI_API_KEY"]
        )
        response = client.models.embed_content(
            model=current_app.config["EMBEDDING_MODEL"],
            contents=text
        )
        return response.embeddings[0].values