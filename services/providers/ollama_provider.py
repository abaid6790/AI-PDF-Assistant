from services.ollama import generate_response
class OllamaProvider:
    def generate(self, prompt):
        return generate_response(prompt)