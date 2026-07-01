import os
import pickle
import faiss
import numpy as np
VECTOR_FOLDER = "data/vectors"
os.makedirs(VECTOR_FOLDER, exist_ok=True)
class VectorStore:
    def __init__(self):
        self.index = None
        self.metadata = []
    def build(self, embedded_chunks):
        """
        Build FAISS index from embeddings.
        """
        vectors = np.array(
            [chunk["embedding"] for chunk in embedded_chunks],
            dtype=np.float32
        )
        dimension = vectors.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(vectors)
        self.metadata = []
        for chunk in embedded_chunks:
            self.metadata.append({
                "id": chunk["id"],
                "text": chunk["text"],
                "word_count": chunk["word_count"],
                "page": chunk.get("page", 1),
                "type": chunk.get("type", "custom")
            })
    def save(self, pdf_name):
        """
        Save index and metadata.
        """
        base_name = os.path.splitext(pdf_name)[0]
        index_path = os.path.join(
            VECTOR_FOLDER,
            f"{base_name}.index"
        )
        metadata_path = os.path.join(
            VECTOR_FOLDER,
            f"{base_name}.pkl"
        )
        faiss.write_index(self.index, index_path)
        with open(metadata_path, "wb") as file:
            pickle.dump(self.metadata, file)
        return index_path, metadata_path
    def load(self, pdf_name):
        """
        Load saved FAISS index.
        """
        base_name = os.path.splitext(pdf_name)[0]
        index_path = os.path.join(
            VECTOR_FOLDER,
            f"{base_name}.index"
        )
        metadata_path = os.path.join(
            VECTOR_FOLDER,
            f"{base_name}.pkl"
        )
        self.index = faiss.read_index(index_path)
        with open(metadata_path, "rb") as file:
            self.metadata = pickle.load(file)
    def total_chunks(self):
        return len(self.metadata)
    def search(self, query_embedding, top_k=5):
        """
        Search the FAISS index and return the most similar chunks.
        """
        if self.index is None:
            raise ValueError("Vector index is not loaded.")
        query = np.array(
            [query_embedding],
            dtype=np.float32
        )
        distances, indices = self.index.search(query, top_k)
        results = []
        for distance, index in zip(distances[0], indices[0]):
            if index == -1:
                continue
            chunk = self.metadata[index].copy()
            chunk["score"] = float(distance)
            results.append(chunk)
        return results
    def exists(self, pdf_name):
        """
        Check if vector files already exist.
        """
        base = os.path.splitext(pdf_name)[0]
        index_file = os.path.join(
            VECTOR_FOLDER,
            f"{base}.index"
        )
        metadata_file = os.path.join(
            VECTOR_FOLDER,
            f"{base}.pkl"
        )
        return (
            os.path.exists(index_file)
            and os.path.exists(metadata_file)
        )