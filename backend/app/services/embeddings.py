from typing import List
import numpy as np
from sentence_transformers import SentenceTransformer

class EmbeddingService:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        # Load model once on initialization
        self.model = SentenceTransformer(model_name)

    def generate_embedding(self, text: str) -> List[float]:
        """
        Generates a normalized embedding for the given text.
        Normalization ensures cosine similarity is just a dot product.
        """
        if not text:
            return []
            
        # generate_embedding returns a numpy array, we convert to list
        # normalize=True automatically handles the normalization
        embedding = self.model.encode(text, normalize_embeddings=True)
        return embedding.tolist()

    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """
        Calculates cosine similarity between two vectors.
        Since vectors are normalized, it is a simple dot product.
        """
        if not vec1 or not vec2:
            return 0.0
            
        a = np.array(vec1)
        b = np.array(vec2)
        
        # Dot product of normalized vectors = Cosine Similarity
        return float(np.dot(a, b))

# Singleton instance
embedding_service = EmbeddingService()
