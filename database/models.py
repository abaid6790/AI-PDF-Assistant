from datetime import datetime

from .database import db

class PDF(db.Model):
    __tablename__ = "pdfs"

    id = db.Column(db.Integer, primary_key=True)

    filename = db.Column(db.String(255), nullable=False)

    original_name = db.Column(db.String(255), nullable=False)

    file_size = db.Column(db.Integer)

    page_count = db.Column(db.Integer, default=0)

    upload_date = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    text_file = db.Column(
        db.String(255)
    )

    status = db.Column(
        db.String(50),
        default="Uploaded"
    )

    # NEW
    document_type = db.Column(
        db.String(80),
        default="General"
    )

    chats = db.relationship(
        "Chat",
        backref="pdf",
        lazy=True,
        cascade="all, delete-orphan"
    )
    
class Chat(db.Model):
    __tablename__ = "chats"

    id = db.Column(db.Integer, primary_key=True)

    pdf_id = db.Column(
        db.Integer,
        db.ForeignKey("pdfs.id"),
        nullable=False
    )

    title = db.Column(
        db.String(255),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    messages = db.relationship(
        "Message",
        back_populates="chat",
        lazy=True,
        cascade="all, delete-orphan"
    )


class Message(db.Model):

    __tablename__ = "messages"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    chat_id = db.Column(
        db.Integer,
        db.ForeignKey("chats.id"),
        nullable=False
    )

    role = db.Column(
        db.String(20),
        nullable=False
    )

    content = db.Column(
        db.Text,
        nullable=False

    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    chat = db.relationship(
        "Chat",
        back_populates="messages"
    )
