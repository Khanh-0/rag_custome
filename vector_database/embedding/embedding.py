# embedding.py
"""
EmbeddingModel wrapper dùng sentence-transformers.
Trên Windows cần chú ý cài torch phù hợp (CPU/CUDA).
"""
import logging
from typing import List
import numpy as np
import torch
from sentence_transformers import SentenceTransformer
from vector_database.config import settings

logger = logging.getLogger(__name__)

class EmbeddingModel:
    def __init__(self):
        self.model_name = settings.EMBEDDINGS_MODEL
        self.dimension = settings.EMBEDDING_DIMENSION
        self.max_input_tokens = settings.MAX_INPUT_TOKENS
        self.batch_size = settings.EMBEDDING_BATCH_SIZE
        self.model_instance = None
        self._init_model()

    def _get_device(self) -> str:
        try:
            if torch.cuda.is_available():
                return "cuda"
        except Exception:
            pass
        try:
            if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
                return "mps"
        except Exception:
            pass
        return "cpu"

    def _init_model(self):
        device = self._get_device()
        logger.info(f"Loading embedding model {self.model_name} on device {device}")
        try:
            self.model_instance = SentenceTransformer(self.model_name, device=device)
            self.model_instance.eval()
            test_embedding = self.model_instance.encode("test", convert_to_numpy=True)
            actual_dimension = len(test_embedding)
            if actual_dimension != self.dimension:
                logger.warning(f"Dimension mismatch: expected {self.dimension}, got {actual_dimension}")
                self.dimension = actual_dimension
            logger.info(f"Embedding model ready. Dimension: {self.dimension}")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise

    def create_single_embedding(self, text: str) -> List[float]:
        text = text.replace("\n", " ").strip()
        if not text:
            return [0.0] * self.dimension
        with torch.no_grad():
            emb = self.model_instance.encode(text, convert_to_numpy=True, normalize_embeddings=True)
        return emb.tolist()

    def create_embeddings_batch(self, texts: List[str], batch_size: int = None) -> List[List[float]]:
        batch_size = batch_size or self.batch_size
        embeddings = []
        try:
            for i in range(0, len(texts), batch_size):
                batch = [t.replace("\n", " ").strip() or " " for t in texts[i:i + batch_size]]
                with torch.no_grad():
                    embs = self.model_instance.encode(batch, convert_to_numpy=True, show_progress_bar=False, normalize_embeddings=True)
                embeddings.extend(embs.tolist())
            return embeddings
        except Exception as e:
            logger.error(f"Batch embedding error: {e}")
            # Fallback: zeros
            return [[0.0] * self.dimension for _ in texts]

    def cosine_similarity(self, a: List[float], b: List[float]) -> float:
        try:
            va = np.array(a); vb = np.array(b)
            na = np.linalg.norm(va); nb = np.linalg.norm(vb)
            if na == 0 or nb == 0:
                return 0.0
            return float(np.dot(va, vb) / (na * nb))
        except Exception:
            return 0.0

    def get_model_info(self) -> dict:
        return {"model": self.model_name, "dimension": self.dimension, "max_input_tokens": self.max_input_tokens}
