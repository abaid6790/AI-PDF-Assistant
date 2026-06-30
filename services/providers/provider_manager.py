from services.providers.ollama_provider import OllamaProvider
class ProviderManager:
    def __init__(self, provider="ollama"):
        self.providers = {
            "ollama": OllamaProvider()
        }
        self.provider = provider
    def generate(self, prompt):
        return self.providers[self.provider].generate(prompt)