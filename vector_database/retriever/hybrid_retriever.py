# hybrid_retriever.py
"""
Hybrid retriever: gọi BM25 + Chroma, rồi fusion (RRF hoặc weighted).
Trả về list kết quả đã merge: [{'id','score','source','content','metadata'}]
"""
from typing import List, Dict
from collections import defaultdict
import math

def reciprocal_rank_fusion(bm25_list, vector_list, k=10, RRF_K=60):
    scores = defaultdict(float)
    # bm25_list: [(id, score, content), ...]
    for rank, (id_, score, *_ ) in enumerate(bm25_list, start=1):
        scores[id_] += 1.0 / (RRF_K + rank)
    for rank, (id_, score, *_ ) in enumerate(vector_list, start=1):
        scores[id_] += 1.0 / (RRF_K + rank)
    sorted_ids = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:k]
    return [(id_, float(sc)) for id_, sc in sorted_ids]

def weighted_fusion(bm25_list, vector_list, alpha=0.5, k=10):
    # Normalize both lists to [0,1] via min-max
    def norm(xs):
        if not xs:
            return {}
        vals = [s for (_, s, *_) in xs]
        lo, hi = min(vals), max(vals)
        if hi == lo:
            return {id_: 1.0 for (id_, s, *_) in xs}
        return {id_: (s - lo) / (hi - lo) for (id_, s, *_) in xs}

    bm25_norm = norm(bm25_list)
    vec_norm = norm(vector_list)
    ids = set(bm25_norm.keys()) | set(vec_norm.keys())
    res = []
    for id_ in ids:
        s = alpha * bm25_norm.get(id_, 0.0) + (1 - alpha) * vec_norm.get(id_, 0.0)
        res.append((id_, s))
    res_sorted = sorted(res, key=lambda x: x[1], reverse=True)[:k]
    return res_sorted

class HybridRetriever:
    def __init__(self, chroma_store, bm25_index, embedder, alpha=0.65, fusion="weighted"):
        """
        chroma_store: instance of ChromaStore
        bm25_index: instance of BM25Index
        embedder: instance of EmbeddingModel
        alpha: weight for BM25 in weighted fusion
        fusion: "weighted" or "rrf"
        """
        self.chroma = chroma_store
        self.bm25 = bm25_index
        self.embedder = embedder
        self.alpha = alpha
        self.fusion = fusion

    def retrieve(self, query: str, top_k=10):
        # BM25
        bm25_res = self.bm25.query(query, top_k=top_k*2)
        # Vector
        q_emb = self.embedder.create_single_embedding(query)
        vector_res = self.chroma.query(q_emb, top_k=top_k*2)

        # Convert formats to common shape: (id, score, content, metadata)
        bm25_list = [(rid, score, content) for (rid, score, content) in bm25_res]
        vec_list = [(rid, score, content, meta) for (rid, score, content, meta) in vector_res]

        if self.fusion == "rrf":
            fused = reciprocal_rank_fusion(bm25_list, [(r[0], r[1], r[2]) for r in vec_list], k=top_k)
        else:
            fused = weighted_fusion(bm25_list, [(r[0], r[1], r[2]) for r in vec_list], alpha=self.alpha, k=top_k)

        # Build final list with enriched fields (fill missing content/metadata from either)
        id2bm = {r[0]: r for r in bm25_list}
        id2vec = {r[0]: r for r in vec_list}
        final = []
        rank = 0
        for id_, score in fused:
            rank += 1
            content = id2vec.get(id_, (None, None, id2bm.get(id_, (None, None, None))[2]))[2] if id2vec.get(id_) else id2bm.get(id_)[2]
            metadata = id2vec.get(id_, (None, None, None, {}))[3] if id2vec.get(id_) else {}
            final.append({
                "id": id_,
                "score": float(score),
                "rank": rank,
                "content": content,
                "metadata": metadata
            })
        return final
