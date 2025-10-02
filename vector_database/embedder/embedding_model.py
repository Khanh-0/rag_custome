# vector_database/embedder/embedding_model.py

from sentence_transformers import SentenceTransformer
from typing import List
from vector_database.config import settings

class EmbeddingModel:
    def __init__(self, model_name: str = None):
        self.model_name = model_name or settings.EMBEDDINGS_MODEL
        self.model = SentenceTransformer(self.model_name)

    def create_single_embedding(self, text: str) -> List[float]:
        return self.model.encode(
            text,
            convert_to_numpy=True,
            normalize_embeddings=True  # chuẩn hóa cosine similarity
        ).tolist()

    def create_batch_embeddings(self, texts: List[str]) -> List[List[float]]:
        return [
            vec.tolist() for vec in self.model.encode(
                texts,
                convert_to_numpy=True,
                batch_size=settings.EMBEDDING_BATCH_SIZE,
                normalize_embeddings=True
            )
        ]
