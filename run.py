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


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=app.config.get("DEBUG", True), port=int(os.environ.get("PORT", 5000)))
