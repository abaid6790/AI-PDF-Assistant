
from .database import db
from .models import PDF, Chat, Message
    
def create_pdf(
    filename,
    original_name,
    file_size
):
    pdf = PDF(
        filename=filename,
        original_name=original_name,
        file_size=file_size
    )

    db.session.add(pdf)
    db.session.commit()

    return pdf


def get_all_pdfs():
    return PDF.query.order_by(
        PDF.upload_date.desc()
    ).all()


def get_pdf(pdf_id):
    return PDF.query.get(pdf_id)


def create_chat(
    pdf_id,
    title
):
    chat = Chat(
        pdf_id=pdf_id,
        title=title
    )

    db.session.add(chat)
    db.session.commit()

    return chat


def get_chat(chat_id):
    return Chat.query.get(chat_id)

def create_chat_for_pdf(pdf):

    chat = Chat(
        pdf_id=pdf.id,
        title=pdf.original_name
    )

    db.session.add(chat)
    db.session.commit()

    return chat
def get_recent_chats():

    return Chat.query.order_by(
        Chat.created_at.desc()
    ).all()

def create_message(chat_id, role, content):
    message = Message(
        chat_id=chat_id,
        role=role,
        content=content
    )
    db.session.add(message)
    db.session.commit()
    return message
def get_messages(chat_id):
    return Message.query.filter_by(
        chat_id=chat_id
    ).order_by(
        Message.created_at.asc()
    ).all()
def get_last_messages(chat_id, limit=10):
    messages = Message.query.filter_by(
        chat_id=chat_id
    ).order_by(
        Message.created_at.desc()
    ).limit(limit).all()
    return list(reversed(messages))

def get_pdf_type(pdf_id):

    pdf = get_pdf(pdf_id)

    if pdf:

        return pdf.document_type

    return "Unknown"