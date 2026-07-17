# StudyMind AI

An AI-powered learning assistant that lets you upload PDFs and chat with
them using Retrieval-Augmented Generation (RAG). Every answer is presented
in **Dual Answer Mode**: a strictly grounded *Answer From PDF* plus a
plain-language *AI Explanation*, along with source citations and a
confidence score.

Built with Flask, SQLAlchemy, FAISS, PyMuPDF, and the Google Gemini API.

---

## ✨ Features

- **Auth**: register, login, logout, email verification, forgot/reset password, profile
- **PDF management**: upload (drag & drop), rename, delete, download, search/sort/filter, favorites
- **RAG pipeline**: extract → clean → chunk → embed (Gemini) → FAISS index → retrieve → generate
- **Dual Answer Mode**: grounded PDF answer + simple AI explanation, with sources and confidence score
- **Chat**: ChatGPT-style UI, Markdown + code highlighting, copy/regenerate/edit/delete, pin/favorite, export to Markdown, per-PDF conversation history
- **AI study tools**: summaries (short/detailed/bullet), flashcards, quizzes (MCQ/True-False/Fill-in-blank) with instant grading, study notes, mind maps, Explain-Like-I'm-10, important questions, interview questions, learning objectives, difficulty analysis, topic/keyword extraction
- **Dashboard**: recent PDFs/chats, stats, study streak, quick actions
- **Global search** across PDFs, chats, messages, and flashcard sets
- **Settings**: theme (dark/light), language, AI temperature, chunk size/overlap, top-K, daily goals, data export, account deletion
- **Study tools**: Pomodoro/study session tracking API, bookmarks
- **Modern UI**: glassmorphism, dark/light themes, responsive, collapsible sidebar, toasts, skeleton-ready, progress bars

---

## 🏗️ Architecture

```
studymind-ai/
├── app/
│   ├── __init__.py          # App factory, extension wiring, blueprint registration
│   ├── config.py            # Environment-based configuration classes
│   ├── models/               # SQLAlchemy models (one file per entity)
│   ├── routes/                # Flask Blueprints (auth, dashboard, pdf, chat, ai_features, search, settings, api)
│   ├── services/               # Business logic: PDF processing, embeddings, FAISS, Gemini, RAG, AI generation
│   ├── utils/                   # Helpers, validators, decorators
│   ├── templates/                # Jinja2 templates (base + layout_app + per-feature folders)
│   └── static/                    # CSS (design system, chat) and JS (app, chat, upload)
├── instance/                # SQLite DB lives here in development
├── uploads/                 # Uploaded PDF files
├── indexes/                 # Per-document FAISS indexes
├── processed_data/          # Reserved for cached intermediate processing artifacts
├── run.py                   # Dev entrypoint (`python run.py`)
├── requirements.txt
├── .env.example
└── README.md
```

### Request flow for a chat question

1. `POST /chat/<id>/message` (app/routes/chat.py)
2. `rag_service.answer_question()`:
   - Embed the question via Gemini
   - Search the PDF's FAISS index (`vectorstore_service.py`) for top-K chunks
   - Ask Gemini for a **grounded** answer using only those chunks (or the "not found" fallback)
   - Ask Gemini for a **general** simple explanation
   - Compute confidence from top retrieval similarity
3. Persist the `Message` row (with sources + confidence) and return JSON
4. `chat.js` renders both answer cards, sources, and confidence bar

### Database schema (see `app/models/`)

`Users`, `PDFs`, `Chunks`, `Chats`, `Messages`, `FlashcardSets` + `Flashcards`,
`Quizzes` + `QuizQuestions`, `Bookmarks`, `UserSettings`, `StudySessions`.

Embeddings themselves are **not** stored in SQL — they live in a per-PDF
FAISS index on disk (`indexes/pdf_<id>.index`); the `Chunk.vector_id` column
links a chunk row back to its position in that index.

---

## 🚀 Getting Started

### 1. Install dependencies

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# then edit .env and set GEMINI_API_KEY and SECRET_KEY
```

Get a Gemini API key at https://aistudio.google.com/apikey.

### 3. Initialize the database

SQLite (default) needs no setup — tables are created automatically the
first time you run the app. To do it explicitly:

```bash
flask --app run.py init-db
```

### 4. Run the app

```bash
python run.py
# or: flask --app run.py run --debug
```

Visit `http://localhost:5000`, register an account, and upload a PDF.

> **Note on email**: this reference build does not send real emails.
> Verification and password-reset links are logged to the console
> (`app.logger.info(...)`) instead — copy them from the terminal. Wire up
> Flask-Mail or a transactional email provider (SendGrid, Postmark, SES)
> for production.

---

## 🗄️ Migrating to PostgreSQL

1. `pip install psycopg2-binary` (already listed, commented out, in `requirements.txt`)
2. Set `DATABASE_URL=postgresql+psycopg2://user:password@host:5432/studymind` in `.env`
3. Initialize Alembic migrations:
   ```bash
   flask --app run.py db init
   flask --app run.py db migrate -m "initial schema"
   flask --app run.py db upgrade
   ```

---

## 🚢 Deployment

This app is stateless aside from the SQLite file, `uploads/`, and
`indexes/` — for real deployments, back those with a managed Postgres
database and object storage (S3/GCS) respectively, and point
`UPLOAD_FOLDER`/`INDEX_FOLDER` at a mounted volume or adapt the services to
read/write from object storage.

```bash
pip install -r requirements.txt
export FLASK_ENV=production
gunicorn "run:app" --workers 3 --threads 2 --bind 0.0.0.0:8000 --timeout 120
```

Put this behind a reverse proxy (nginx/Caddy) that terminates TLS and
serves `/static` directly for best performance. Set `SESSION_COOKIE_SECURE`
(already on in `ProductionConfig`) and a strong random `SECRET_KEY`.

### Background processing

PDF processing currently runs **synchronously** inside the upload request
(`pdf_service.process_pdf_pipeline`) for simplicity. For production with
larger documents, move that call into a task queue (Celery + Redis, or RQ)
so uploads return immediately and processing status is polled/streamed —
the `PDF.processing_status` field already models `pending → processing →
completed/failed` for exactly this purpose.

---

## 🩺 Troubleshooting: "quota exceeded" or "model not found" errors

Google periodically retires Gemini model versions and tightens free-tier
access, so a hardcoded model name that works today can start returning
errors later. Two you may hit:

- **`429 RESOURCE_EXHAUSTED` / quota exceeded (limit: 0)**: the model in
  `GEMINI_CHAT_MODEL` has no free-tier allowance left on your project (often
  because it's been deprecated - Google sets deprecated models to 0 quota
  rather than deleting them outright).
- **`404 NOT_FOUND` / "no longer available to new users"**: the model has
  been fully retired, or restricted to accounts that were already using it
  before a cutoff date.

**Fix**: this project defaults `GEMINI_CHAT_MODEL` to `gemini-flash-latest`,
Google's "latest" alias - it always points to whatever Flash model is
currently stable, and Google emails a 2-week notice before ever changing
what it points to. If you've overridden it in `.env` with a specific dated
model string and hit either error above, either:

1. Set `GEMINI_CHAT_MODEL=gemini-flash-latest` (or delete the line entirely
   to use that default), or
2. Check https://ai.google.dev/gemini-api/docs/models for the current list
   of stable/preview models and their free-tier status, and pick one
   explicitly (e.g. `gemini-3.5-flash`, `gemini-3.1-flash-lite`).

If quota is genuinely exhausted (not just a bad model name), either wait for
it to reset or enable billing on the project behind your API key at
https://aistudio.google.com/apikey - Gemini's paid tier is inexpensive and
removes the free-tier request caps.

---

## 🔒 Security notes

- Passwords hashed with Werkzeug's `generate_password_hash` (PBKDF2)
- CSRF protection via Flask-WTF on all forms (token also exposed via
  `<meta name="csrf-token">` for JS `fetch` calls)
- File uploads validated by extension and size (`MAX_CONTENT_LENGTH`)
- Per-route rate limiting on auth and upload endpoints (Flask-Limiter)
- Ownership checks (`@owns_pdf`) prevent cross-account access to PDFs/chats/etc.
- SQL injection is mitigated by using the SQLAlchemy ORM throughout (no raw string SQL)

For production, also add: HTTPS everywhere, a real email provider for
verification/reset flows, structured logging/monitoring, and a WAF or
managed rate-limiting layer in front of the app.

---

## 🧩 Extending this build

Several "nice-to-have" items from the spec are intentionally left as clear
extension points rather than stubbed with fake behavior:

- **Leaderboard / offline mode**: marked optional in the spec; not implemented.
- **Streaming chat responses**: `GeminiService.stream()` already exists;
  wire it to a `/chat/<id>/message/stream` SSE endpoint and update `chat.js`
  to consume it for token-by-token rendering.
- **OCR for scanned PDFs**: `pdf_processor.py` raises a clear error today;
  plug in `pytesseract` or a cloud OCR API when a page has no extractable text.
- **Caching**: add Flask-Caching around `ai_generation_service` calls keyed
  by `(pdf_id, tool, params)` to avoid re-generating identical summaries/quizzes.

---

## 🛠️ Tech Stack

| Layer | Choice |
|---|---|
| Backend | Python, Flask, Blueprints |
| ORM | SQLAlchemy + Flask-Migrate (Alembic) |
| Database | SQLite (dev) → PostgreSQL (prod) |
| Auth | Flask-Login, Werkzeug password hashing |
| AI | Google Gemini (`gemini-2.0-flash` chat, `gemini-embedding-001` embeddings) |
| Vector store | FAISS (per-document flat index) |
| PDF parsing | PyMuPDF |
| Frontend | Server-rendered Jinja2 + vanilla JS, marked.js + highlight.js via CDN |
| Styling | Hand-written CSS design system (glassmorphism, dark/light themes) |
