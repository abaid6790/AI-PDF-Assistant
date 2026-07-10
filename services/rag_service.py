from flask import current_app

from core.context_builder import ContextBuilder
from core.prompt_builder import PromptBuilder
from core.response_formatter import ResponseFormatter
from core.retrieval_filter import RetrievalFilter
import json
from core.question_rewriter import QuestionRewriter
from services.gemini_service import GeminiService
from services.retrieval_service import RetrievalService
from database.crud import (
    get_last_messages,
    get_pdf_type
)

class RAGService:
    """
    Complete RAG pipeline.
    """

    @staticmethod
    def ask(chat_id, pdf_filename, question):

        # -----------------------------
        # Chat History
        # -----------------------------

        history = get_last_messages(
            chat_id,
            limit=10
        )

        document_type = get_pdf_type(
            chat_id
        )
        # -----------------------------
        # Rewrite follow-up question
        # -----------------------------

        search_question = QuestionRewriter.rewrite(
            history,
            question
        )

        # -----------------------------
        # Retrieve relevant chunks
        # -----------------------------

        results = RetrievalService.retrieve(
            pdf_filename,
            search_question
        )

        # -----------------------------
        # Filter results
        # -----------------------------

        results = RetrievalFilter.filter(
            results,
            current_app.config["SIMILARITY_THRESHOLD"],
            current_app.config["MAX_CONTEXT_CHUNKS"]
        )

        # -----------------------------
        # Build Context
        # -----------------------------

        context = ContextBuilder.build(
            results,
            current_app.config["MAX_CONTEXT_CHARACTERS"]
        )

        # -----------------------------
        # Prompt
        # -----------------------------

        prompt = PromptBuilder.question(
            context,
            history,
            question,
            document_type
        )

        # -----------------------------
        # Gemini
        # -----------------------------

        response = GeminiService.generate(
            prompt
        )

        # -----------------------------
        # Parse JSON
        # -----------------------------

        try:

            data = json.loads(response)

        except Exception:

            data = {

                "pdf_answer": response,

                "ai_explanation": ""

            }

        # -----------------------------
        # Source Pages
        # -----------------------------
        pages = sorted(
            list(
                set(
                    item["page"]
                    for item in results
                )
            )
        )
        highest_score = 0
        if results:
            highest_score = max(
                item["score"]
                for item in results
            )
        confidence = round(
            highest_score * 100,
            1
        )
        confidence = min(confidence, 100)
        return {
            "pdf_answer": data["pdf_answer"],
            "ai_explanation": data["ai_explanation"],
            "pages": pages,
            "confidence": confidence,
            "sources": results
        }