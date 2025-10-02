# cross_reranker.py
from typing import List, Dict

class CrossEncoderReranker:
    """
    Rerank a list of documents using a cross-encoder model.
    """

    def __init__(self, model):
        """
        model: a cross-encoder model instance with a .predict(pairs) method
               or a callable: List[(query, doc)] -> List[float]
        """
        self.model = model

    def rerank(self, query: str, candidates: List[Dict], top_k: int = 10) -> List[Dict]:
        """
        candidates: list of dicts with at least 'content' key
        Returns top_k reranked candidates
        """
        if not candidates:
            return []

        # 1. Prepare (query, doc) pairs
        pairs = [(query, doc['content']) for doc in candidates]

        # 2. Get cross-encoder scores
        scores = self.model.predict(pairs)

        # 3. Attach scores
        for doc, score in zip(candidates, scores):
            doc['score'] = float(score)

        # 4. Sort by score descending
        reranked = sorted(candidates, key=lambda x: x['score'], reverse=True)

        # 5. Return top_k
        return reranked[:top_k]
