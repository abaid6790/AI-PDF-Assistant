"""
Entry point for running StudyMind AI locally.

    python run.py

For production, use a WSGI server instead, e.g.:

    gunicorn "run:app" --workers 3 --bind 0.0.0.0:8000
"""
import os

from app import create_app, db

app = create_app(os.environ.get("FLASK_ENV", "development"))


@app.shell_context_processor
def make_shell_context():
    """Lets `flask shell` auto-import common objects."""
    from app.models import User, PDF, Chunk, Chat, Message, FlashcardSet, Flashcard, Quiz, QuizQuestion
    return dict(db=db, User=User, PDF=PDF, Chunk=Chunk, Chat=Chat, Message=Message,
                FlashcardSet=FlashcardSet, Flashcard=Flashcard, Quiz=Quiz, QuizQuestion=QuizQuestion)


@app.cli.command("init-db")
def init_db():
    """Create all database tables (quick-start alternative to Alembic migrations)."""
    with app.app_context():
        db.create_all()
        print("Database tables created.")


@app.cli.command("prune-empty-chats")
def prune_empty_chats():
    """Deletes conversations with zero messages - cleans up any empty chats
    created before the lazy-chat-creation fix (a 'New Conversation' used to
    be written to the database immediately, even if the user never sent a
    message; that's no longer the case for new chats, but old empty ones
    from before the fix aren't removed automatically)."""
    with app.app_context():
        from app.models.chat import Chat

        empty_chats = [c for c in Chat.query.all() if c.messages.count() == 0]
        count = len(empty_chats)
        for chat in empty_chats:
            db.session.delete(chat)
        db.session.commit()
        print(f"Deleted {count} empty conversation(s).")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=app.config.get("DEBUG", True), port=int(os.environ.get("PORT", 5000)))
