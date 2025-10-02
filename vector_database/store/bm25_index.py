# bm25_index.py
"""
Simple BM25 index using rank_bm25 + nltk word_tokenize.
Lưu index trong bộ nhớ. Nếu cần on-disk, đổi sang Whoosh/Elasticsearch.
"""
from rank_bm25 import BM25Okapi
import nltk
from typing import List, Tuple
import os

try:
    nltk.data.find('tokenizers/punkt')
except Exception:
    nltk.download('punkt')

class BM25Index:
    def __init__(self):
        self.corpus = []
        self.ids = []
        self.tokenized = []
        self.bm25 = None

    def build(self, docs: List[dict]):
        """
        docs: list of {'id':..., 'content':...}
        """
        self.corpus = [d['content'] for d in docs]
        self.ids = [d['id'] for d in docs]
        self.tokenized = [nltk.word_tokenize(c.lower()) for c in self.corpus]
        self.bm25 = BM25Okapi(self.tokenized)

    def add_documents(self, docs: List[dict]):
        # append mode
        for d in docs:
            self.corpus.append(d['content'])
            self.ids.append(d['id'])
            self.tokenized.append(nltk.word_tokenize(d['content'].lower()))
        self.bm25 = BM25Okapi(self.tokenized)

    def query(self, q: str, top_k: int = 10) -> List[Tuple[str, float, str]]:
        q_tok = nltk.word_tokenize(q.lower())
        if not self.bm25:
            return []
        scores = self.bm25.get_scores(q_tok)
        top_idx = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
        results = []
        for i in top_idx:
            results.append((self.ids[i], float(scores[i]), self.corpus[i]))
        return results
