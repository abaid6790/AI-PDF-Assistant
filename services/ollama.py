import ollama
# Models
EMBED_MODEL = "nomic-embed-text:latest"
CHAT_MODEL = "qwen2.5:0.5b"
# Check Ollama Connection
def check_ollama():
    """
    Verify that the Ollama server is running.
    """
    try:
        ollama.list()
        return True
    except Exception:
        raise RuntimeError(
            "Cannot connect to Ollama.\n"
            "Start Ollama using:\n\n"
            "    ollama serve"
        )
# Check Model Exists
def check_model(model_name):
    """
    Verify that a model exists in Ollama.
    Supports models with or without tags (e.g. :latest).
    """
    models = ollama.list()
    available = []
    if isinstance(models, dict):
        model_list = models.get("models", [])
        for model in model_list:
            if isinstance(model, dict):
                name = model.get("model") or model.get("name")
                if name:
                    available.append(name)
    else:
        model_list = getattr(models, "models", [])
        for model in model_list:
            name = (
                getattr(model, "model", None)
                or getattr(model, "name", None)
            )
            if name:
                available.append(name)
    # Accept exact name OR :latest tag
    for available_model in available:
        if (
            available_model == model_name
            or available_model.startswith(model_name + ":")
        ):
            return True
    raise RuntimeError(
        f"\nModel '{model_name}' not found.\n\n"
        f"Installed models:\n"
        + "\n".join(available)
    )
# Generate Single Embedding
def generate_embedding(text):
    """
    Generate embedding for one chunk.
    """
    response = ollama.embed(
        model=EMBED_MODEL,
        input=text
    )
    # Compatible with multiple Ollama versions
    if isinstance(response, dict):
        return response["embeddings"][0]
    return response.embeddings[0]
# Embed All Chunk
def embed_chunks(chunks):
    """
    Generate embeddings for all chunks.
    """
    check_ollama()
    check_model(EMBED_MODEL)
    embedded_chunks = []
    total = len(chunks)
    print("\nGenerating Embeddings...\n")
    for index, chunk in enumerate(chunks, start=1):
        print(f"[{index}/{total}]")
        vector = generate_embedding(chunk["text"])
        embedded_chunks.append({
            "id": chunk["id"],
            "text": chunk["text"],
            "word_count": chunk["word_count"],
            "page": chunk.get("page", 1),
            "type": chunk.get("type", "custom"),
            "embedding": vector
        })
    print("\nEmbedding Completed.\n")
    return embedded_chunks
# Chat Model (Phase 4)
def generate_response(prompt):
    """
    Generate LLM response.
    """
    check_ollama()
    check_model(CHAT_MODEL)
    response = ollama.chat(
    model=CHAT_MODEL,
    options={
        "temperature": 0,
        "top_p": 0.1,
        "num_predict": 250
    },
    messages=[
        {
            "role": "system",
            "content": (
                "You answer ONLY from the provided context. "
                "Never use outside knowledge. "
                "If the answer is missing, reply exactly: "
                "'I couldn't find this information in the uploaded PDF.'"
            )
        },
        {
            "role": "user",
            "content": prompt
        }
    ]
)
    if isinstance(response, dict):
        return response["message"]["content"]
    return response.message.content