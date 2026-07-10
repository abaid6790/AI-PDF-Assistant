from services.gemini_service import GeminiService


class DocumentClassifier:

    @staticmethod
    def detect(text):

        prompt = f"""
You are an intelligent document classifier.

Classify this document into ONLY ONE category.

Possible Categories:

- Textbook
- Research Paper
- Lecture Notes
- Assignment
- Question Bank
- Story
- Article
- Report
- Documentation
- Law Document
- Medical Notes
- Programming Notes
- Presentation Slides
- Thesis
- Unknown

Return ONLY the category name.

Document:

{text[:4000]}
"""

        return GeminiService.generate(prompt).strip()