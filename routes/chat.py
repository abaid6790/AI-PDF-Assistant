from flask import (
    Blueprint,render_template,request,jsonify
)
from database.crud import (
    get_chat,get_recent_chats,get_pdf,create_message,get_messages
)
from services.rag_service import RAGService
chat_bp = Blueprint(
    "chat",
    __name__
)
@chat_bp.route("/chat/<int:chat_id>")
def chat(chat_id):
    chat = get_chat(chat_id)
    chats = get_recent_chats()
    messages = get_messages(chat.id)
    return render_template(
        "chat.html",
        chat=chat,
        chats=chats,
        messages=messages
    )
@chat_bp.route("/chat/ask", methods=["POST"])
def ask():
    data = request.get_json()
    chat_id = data.get("chat_id")
    question = data.get("question")
    chat = get_chat(chat_id)
    if chat is None:
        return jsonify({
            "success": False,
            "message": "Chat not found."
        }), 404
    pdf = get_pdf(chat.pdf_id)
    create_message(
        chat.id,
        "user",
        question
    )
    result = RAGService.ask(
        chat.id,
        pdf.filename,
        question
    )
    assistant_message = (
        "📄 PDF Answer\n\n"
        + result["pdf_answer"]
        + "\n\n"
        + "🤖 AI Explanation\n\n"
        + result["ai_explanation"]
    )
    create_message(
        chat.id,
        "assistant",
        assistant_message
    )
    return jsonify({
        "success": True,
        "pdf_answer": result["pdf_answer"],
        "ai_explanation": result["ai_explanation"],
        "pages": result["pages"],
        "sources": result["sources"],
        # "chunks": result["chunks"],
        "confidence": result["confidence"]
    })