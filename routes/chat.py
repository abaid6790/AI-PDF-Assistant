from flask import Blueprint
from flask import jsonify
from flask import request
from services.rag import answer_question
from services.rag import retrieve_chunks
from services.chat_memory import clear_history
chat_bp = Blueprint("chat", __name__)
@chat_bp.route("/search", methods=["POST"])
def search():
    data = request.get_json()
    pdf = data.get("pdf")
    question = data.get("question")
    if not pdf:
        return jsonify({
            "success": False,
            "message": "No PDF selected."
        }), 400
    if not question:
        return jsonify({
            "success": False,
            "message": "Question cannot be empty."
        }), 400
    result = answer_question(
        pdf,
        question
    )
    return jsonify({
        "success": True,
        "pdf_answer": result["pdf_answer"],
        "ai_answer": result["ai_answer"]
    })
@chat_bp.route("/new_chat", methods=["POST"])
def new_chat():
    clear_history()
    return jsonify({
        "success": True
    })