import faiss
import numpy as np


class Retriever:

    @staticmethod
    def search(index, query_embedding, top_k):

        query = np.array(
            [query_embedding],
            dtype="float32"
        )

        distances, indices = index.search(
            query,
            top_k
        )

        return distances[0], indices[0]