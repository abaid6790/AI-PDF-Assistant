# AI PDF Assistant

A ChatGPT-like PDF Assistant built with Flask and Ollama.

## Features

- Upload PDF
- Chat with PDF
- Exact PDF Answers
- AI Explanation
- Semantic Search
- Local RAG
- Multiple Chunking Strategies
- Light/Dark Theme
- Responsive UI

---

## Tech Stack

- Python
- Flask
- Ollama
- FAISS
- PyMuPDF
- HTML
- CSS
- JavaScript

---

## Installation

Clone the project

```bash
git clone <repository_url>
```

Create virtual environment

```bash
python -m venv venv
```

Activate

Windows

```bash
venv\Scripts\activate
```

Install packages

```bash
pip install -r requirements.txt
```

Install Ollama

https://ollama.com/download

Pull models

```bash
ollama pull llama3.2:1b
ollama pull nomic-embed-text
```

Start Ollama

```bash
ollama serve
```

Run project

```bash
python app.py
```

Open

```
http://127.0.0.1:5000
```

---

## Project Structure

```
pdf/
│
├── app.py
├── config.py
├── routes/
├── services/
├── static/
├── templates/
├── uploads/
├── vectors/
├── requirements.txt
└── README.md
```

---

## Current Features

- PDF Upload
- PDF Extraction
- Chunking
- Embeddings
- Vector Search
- Exact PDF Answers
- AI Explanation
- Intent Detection

---

## Planned Features

- Gemini Support
- Multiple PDFs
- Chat History
- PDF Summary
- Quiz Generator
- Flashcards
- Notes Generator
- Citation Support
- Voice Assistant