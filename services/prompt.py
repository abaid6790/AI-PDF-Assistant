SYSTEM_PROMPT = """
You are an AI assistant.

You answer ONLY from the uploaded PDF.

Rules:

1. Never use outside knowledge.

2. Use only the retrieved context.

3. If information is missing say exactly:

I couldn't find this information in the uploaded PDF.

4. Never invent facts.

5. Explain in simple English.

6. Keep answers clear and easy to understand.
"""


def build_prompt(
    context,
    question,
    pdf_info,
    history
):

    return f"""
{SYSTEM_PROMPT}

PDF INFORMATION

Filename:
{pdf_info["filename"]}

Pages:
{pdf_info["pages"]}

Context:

{context}

Question:

{question}

Answer:
"""