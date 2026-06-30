import re
from collections import Counter
from services.ollama import generate_embedding
from services.vector_store import VectorStore
from services.prompt import build_prompt
from services.ollama import generate_response
from services.providers.provider_manager import ProviderManager
from services.pdf_context import get_pdf_context
from services.intent import detect_intent
from services.chat_memory import add_message
from services.chat_memory import get_history
class TextChunker:
    """
    Splits extracted PDF text into overlapping chunks.
    """
    def __init__(self, chunk_size=500, overlap=100):
        self.chunk_size = chunk_size
        self.overlap = overlap
    def clean_text(self, text):
        """
        Clean unnecessary whitespace.
        """
        text = re.sub(r"\s+", " ", text)
        return text.strip()
    def split_text(self, text):
        """
        Split text into overlapping chunks.
        """
        text = self.clean_text(text)
        words = text.split()
        chunks = []
        start = 0
        chunk_id = 1
        while start < len(words):
            end = start + self.chunk_size
            chunk_words = words[start:end]
            chunk_text = " ".join(chunk_words)
            chunks.append({
                "id": chunk_id,
                "text": chunk_text,
                "word_count": len(chunk_words)
            })
            chunk_id += 1
            start += self.chunk_size - self.overlap
        return chunks
def create_chunks(text, chunk_size=120, overlap=20):
        """
        Convenience function.
        """
        chunker = TextChunker(chunk_size, overlap)
        return chunker.split_text(text)
def retrieve_chunks(pdf_name, question, top_k=5):
        """
        Retrieve the most relevant chunks for a question.
        """
        vector_store = VectorStore()
        vector_store.load(pdf_name)
        question_embedding = generate_embedding(question)
        return vector_store.search(
            question_embedding,
            top_k
        )
def answer_question(pdf_name, question):
    chunks = retrieve_chunks(
    pdf_name,
    question,
    top_k=10
    )
    chunks = rerank_chunks(
        chunks,
        question
    )
    chunks = chunks[:3]
    pdf_answer = get_exact_pdf_answer(
        chunks,
        question
    )
    print("\nRetrieved Chunks:\n")
    for chunk in chunks:
        print("=" * 60)
        print(f"Keyword Score: {chunk['keyword_score']}")
        print(chunk["text"][:300])
        print()
    intent = detect_intent(question)
    print(f"Intent : {intent}")
    context = build_context(chunks)
    pdf_info = get_pdf_context(pdf_name)
    history = build_history(
        get_history()
    )
    if intent == "definition":
        prompt = f"""
    You are answering ONLY from the uploaded PDF.

    PDF INFORMATION

    Filename:
    {pdf_info["filename"]}

    Pages:
    {pdf_info["pages"]}

    Conversation History
    {history}

    Context:
    {context}

    Question:
    {question}

    Instructions:

    - Read ONLY the context.
    - Ignore everything you already know.
    - Answer ONLY the asked question.
    - Do NOT answer other questions.
    - If the answer is missing say:
    "I couldn't find this information in the uploaded PDF."
    - After answering, explain it in simple words in 2-3 sentences.

    Answer:
    """
    elif intent == "summary":
        prompt = f"""
    You are summarizing ONLY the uploaded PDF.

    PDF INFORMATION

    Filename:
    {pdf_info["filename"]}

    Pages:
    {pdf_info["pages"]}

    Conversation History
    {history}

    Context:
    {context}

    Instructions:

    - Read only the context.
    - Do not add outside knowledge.
    - Write 5-8 bullet points.
    - Keep each bullet short.

    Summary:
    """
    elif intent == "comparison":
         prompt = f"""
    You are answering ONLY from the uploaded PDF.

    PDF INFORMATION

    Filename:
    {pdf_info["filename"]}

    Pages:
    {pdf_info["pages"]}

    Conversation History
    {history}

    Context:
    {context}

    Question:
    {question}

    Instructions:

    - Compare only the concepts mentioned.
    - Make a markdown table.
    - Do not add outside knowledge.

    Comparison:
    """

    elif intent == "quiz":
        prompt = f"""
    You are creating a quiz ONLY from the uploaded PDF.

    PDF INFORMATION

    Filename:
    {pdf_info["filename"]}

    Pages:
    {pdf_info["pages"]}

    Conversation History
    {history}

    Context:
    {context}

    Instructions:

    - Create exactly 5 MCQs.
    - Each MCQ must have 4 options.
    - Put the answer below each question.
    - Do not invent questions.

    Quiz:
    """
    else:
        prompt = build_prompt(
            context,
            question,
            pdf_info,
            history
        )
    ai_answer = ""
    try:
        provider = ProviderManager()
        ai_answer = provider.generate(prompt)
        add_message("user", question)
        add_message("assistant", ai_answer)
        if pdf_answer:
            ai_answer = (
                pdf_answer +
                "\n\nIn simple words: " +
                ai_answer
            )
        return {
            "pdf_answer": pdf_answer,
            "ai_answer": ai_answer
        }
    except Exception as e:
        print(e)
        ai_answer = "AI explanation unavailable."
    return {
        "pdf_answer": pdf_answer,
        "ai_answer": ai_answer
    }
def build_context(chunks):
    context = []
    for chunk in chunks:
        text = chunk["text"]
        match = re.search(
            r"Question:\s*(.*?)\nAnswer:\s*(.*)",
            text,
            re.DOTALL
        )
        if match:
            q = match.group(1).strip()
            a = match.group(2).strip()
            context.append(
                f"Question: {q}\nAnswer: {a}"
            )
        else:
            context.append(
                f"""
                Relevant PDF Content
                {chunk["text"]}
                """
                )
    return "\n\n".join(context)
def rerank_chunks(chunks, question):
    """
    Boost chunks that contain more question keywords.
    """
    question_words = re.findall(
        r"\w+",
        question.lower()
    )
    question_counter = Counter(question_words)
    scored = []
    for chunk in chunks:
        text = chunk["text"].lower()
        score = 0
        for word in question_counter:
            score += text.count(word)
        chunk["keyword_score"] = score
        scored.append(chunk)
    scored.sort(
        key=lambda x: x["keyword_score"],
        reverse=True
    )
    return scored
def get_exact_pdf_answer(chunks, question):
    """
    Return exact PDF answer if question matches.
    """
    question = question.lower().strip()
    for chunk in chunks:
        text = chunk["text"]
        match = re.search(
            r"Question:\s*(.*?)\nAnswer:\s*(.*)",
            text,
            re.DOTALL
        )
        if not match:
            continue
        pdf_question = match.group(1).lower().strip()
        pdf_answer = match.group(2).strip()
        if pdf_question == question:
                return pdf_answer
        if question in pdf_question:
                return pdf_answer
    return None
def build_history(history):
    if not history:
        return "No previous conversation."
    text = ""
    for item in history:
        text += f"{item['role']} : {item['content']}\n"
    return text