# RAG Hybrid - Chroma + BM25 (Windows)

Hướng dẫn nhanh:
1. Tạo virtualenv:
   python -m venv .venv
   .venv\Scripts\activate

2. Cài dependencies:
   pip install -r requirements.txt
   (lưu ý: cài torch phù hợp)

3. Chạy ingest:
   run_ingest.bat C:\path\to\your\docs
   (hoặc) python ingest_pipeline.py --input "C:\path\to\docs"

4. Dùng HybridRetriever:
   from vector_database.store.chroma_store import ChromaStore
   from vector_database.store.bm25_index import BM25Index
   from vector_database.embedding.embedding import EmbeddingModel
   from vector_database.retriever.hybrid_retriever import HybridRetriever

   chroma = ChromaStore()
   bm25 = BM25Index()
   embedder = EmbeddingModel()
   retriever = HybridRetriever(chroma, bm25, embedder)
   results = retriever.retrieve("câu hỏi của bạn", top_k=5)
