# # chroma_store.py
# """
# Chroma wrapper (persistent). Dùng duckdb+parquet backend (tương thích Windows).
# """
# from chromadb import Client
# from chromadb.config import Settings
# from typing import List
# from vector_database.config import settings
# import os

# class ChromaStore:
#     def __init__(self, persist_dir: str = None, collection_name: str = "documents"):
#         persist_dir = persist_dir or settings.CHROMA_PERSIST_DIRECTORY
#         os.makedirs(persist_dir, exist_ok=True)
#         self.client = Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=persist_dir))
#         self.col = self.client.get_or_create_collection(name=collection_name)

#     def add(self, ids: List[str], embeddings: List[List[float]], metadatas: List[dict], documents: List[str]):
#         # documents: plain text
#         self.col.add(ids=ids, embeddings=embeddings, metadatas=metadatas, documents=documents)
#         try:
#             self.client.persist()
#         except Exception:
#             # older chroma versions may not require explicit persist
#             pass

#     def query(self, query_embedding: List[float], top_k: int = 10):
#         res = self.col.query(query_embeddings=[query_embedding], n_results=top_k,
#                              include=['ids', 'metadatas', 'documents', 'distances'])
#         # return list of tuples (id, score, doc, metadata)
#         out = []
#         if res and 'ids' in res and len(res['ids']) > 0:
#             ids = res['ids'][0]
#             docs = res.get('documents', [[]])[0]
#             metas = res.get('metadatas', [[]])[0]
#             distances = res.get('distances', [[]])[0]
#             for _id, d, doc, m in zip(ids, distances, docs, metas):
#                 # chroma distance is cosine distance if embeddings normalized; convert to similarity
#                 score = 1.0 - d if d is not None else 0.0
#                 out.append((_id, float(score), doc, m))
#         return out
"""
Chroma wrapper (persistent). Dùng duckdb+parquet backend (tương thích Windows).
"""
import chromadb
from typing import List
from vector_database.config import settings
import os

class ChromaStore:
    def __init__(self, persist_dir: str = None, collection_name: str = "documents"):
        persist_dir = persist_dir or settings.CHROMA_PERSIST_DIRECTORY
        os.makedirs(persist_dir, exist_ok=True)

        # ✅ Dùng PersistentClient thay vì Client(Settings(...))
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.col = self.client.get_or_create_collection(name=collection_name)

    def add(self, ids: List[str], embeddings: List[List[float]], metadatas: List[dict], documents: List[str]):
        # documents: plain text
        self.col.add(ids=ids, embeddings=embeddings, metadatas=metadatas, documents=documents)
        # ❌ không cần self.client.persist() nữa (PersistentClient tự lo)
        # Nhưng nếu muốn backward compat, có thể giữ try/except:
        try:
            self.client.persist()
        except Exception:
            pass

    def query(self, query_embedding: List[float], top_k: int = 10):
        res = self.col.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=['metadatas', 'documents', 'distances']
        )
        out = []
        if res and 'ids' in res and len(res['ids']) > 0:
            ids = res['ids'][0]
            docs = res.get('documents', [[]])[0]
            metas = res.get('metadatas', [[]])[0]
            distances = res.get('distances', [[]])[0]
            for _id, d, doc, m in zip(ids, distances, docs, metas):
                # chroma distance mặc định là cosine distance → chuyển thành similarity
                score = 1.0 - d if d is not None else 0.0
                out.append((_id, float(score), doc, m))
        return out
