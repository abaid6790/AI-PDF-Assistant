from google import genai
from google.genai.errors import APIError
from google.genai import types

from flask import current_app


class GeminiService:
    """
    Professional Gemini interface for StudyMind AI.

    Features
    --------
    • Low hallucination
    • Educational responses
    • JSON output
    • Deterministic generation
    • Easy future upgrades
    """

    MODEL_NAME = "gemini-2.5-flash"

    SYSTEM_INSTRUCTION = """
You are StudyMind AI.

You are an expert educational assistant.

Your job is to help students understand uploaded documents.

Rules:

1. Always answer using the provided prompt.

2. Never invent information for the PDF answer.

3. If information is unavailable, say exactly:

"I could not find this information in the uploaded PDF."

4. The AI explanation may use your own knowledge.

5. Use professional educational language.

6. If the question is about programming:
   - Write clean and correct code.
   - Use proper formatting.
   - Add short comments only when helpful.
   - Explain the logic briefly.
   - Mention time and space complexity when applicable.

7. If the question is theoretical:
   - Begin with a clear definition.
   - Explain the concept in simple language.
   - Include important points.
   - Mention advantages if applicable.
   - Mention disadvantages if applicable.
   - Give a real-world example whenever appropriate.
   - Use bullet points where helpful.

8. Never include markdown like:

```json

or

Return ONLY raw JSON.
JSON must always follow this structure:

{
"pdf_answer":"",
"ai_explanation":""
}
"""

    @staticmethod
    def generate(prompt):

        client = genai.Client(
            api_key=current_app.config["GEMINI_API_KEY"]
        )

        try:

            response = client.models.generate_content(

                model=GeminiService.MODEL_NAME,

                contents=prompt,

                config=types.GenerateContentConfig(

                    system_instruction=GeminiService.SYSTEM_INSTRUCTION,

                    temperature=0.1,

                    top_p=0.9,

                    top_k=40,

                    max_output_tokens=2048,

                    response_mime_type="application/json"

                )

            )

            if response.text:

                return response.text.strip()

            return """

    {
    "pdf_answer":"No response generated.",
    "ai_explanation":""
    }
    """

        except APIError as e:

            print("\n========== GEMINI API ERROR ==========")
            print(e)
            print("======================================\n")

            return """

    {
    "pdf_answer":"Gemini is temporarily unavailable.",
    "ai_explanation":"Please try again in a few moments."
    }
    """

        except Exception as e:

            print("\n========== GEMINI ERROR ==========")
            print(e)
            print("==================================\n")

            return """

    {
    "pdf_answer":"Unexpected error.",
    "ai_explanation":"An internal error occurred while generating the response."
    }
    """
