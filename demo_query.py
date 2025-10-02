
# demo_rag.py
import os
from dotenv import load_dotenv
load_dotenv()  # đọc biến từ .env

from vector_database.config import settings
from vector_database.embedder.embedding_model import EmbeddingModel
from vector_database.store.chroma_store import ChromaStore
from vector_database.store.bm25_index import BM25Index
from vector_database.retriever.hybrid_retriever import HybridRetriever
from vector_database.utils.prompt_loader import build_chat_prompt, load_system_prompt

# chuẩn hoá markdown
from rich.console import Console
from rich.markdown import Markdown

console = Console()


from vector_database.retriever.cross_reranker import CrossEncoderReranker
from sentence_transformers import CrossEncoder  # hoặc model bạn dùng
# Load model theo settings
cross_model = CrossEncoder(settings.CROSS_ENCODER_MODEL)
reranker = CrossEncoderReranker(cross_model)


#GG gemini
from vector_database.utils.gemini_client import generate_answer




def init_rag_pipline():
    "khởi tạo model và retriever và model một lần"
    embedder = EmbeddingModel()
    chroma = ChromaStore(persist_dir=settings.CHROMA_PERSIST_DIRECTORY)
    bm25 = BM25Index()
    retriever = HybridRetriever(chroma,bm25,embedder,alpha=0.4,fusion="weighted")
    system_prompt = load_system_prompt()
    return retriever,system_prompt 
    
def rag_pipline(query:str , retriever , system_prompt):
    
    #1. context
    candidates = retriever.retrieve(query,top_k = 50)
    
    #2. Rerank
    results = reranker.rerank(query,candidates,top_k= 10)
    
    #3. Build prompt
    context = "\n\n".join([r["content"] for r in results])
    
    user_prompt = build_chat_prompt(context,query)
    
    #4. Gọi Gemini
    
    response_text = generate_answer(system_prompt , user_prompt , context , query)
    
    return response_text   
    
    
# #CLI test (nếu chạy trực tiếp file này)
# if __name__ == "__main__":
#     retriever, system_prompt = init_rag_pipeline()
#     while True:
#         q = input("\nNhập câu hỏi (gõ 'exit' để thoát):\n> ")
#         if q.strip().lower() == "exit":
#             break
#         answer = rag_pipeline(q, retriever, system_prompt)
#         print("\n--- Trả lời ---\n", answer)


# def Rag_pipline():
#     print("Khởi tạo retriever + LLM RAG...")
#     embedder = EmbeddingModel()
#     chroma = ChromaStore(persist_dir=settings.CHROMA_PERSIST_DIRECTORY)
#     bm25 = BM25Index()
#     retriever = HybridRetriever(chroma, bm25, embedder, alpha=0.4, fusion="weighted")

#     system_prompt = load_system_prompt()

#     while True:
#         q = input("\nNhập câu hỏi (gõ 'exit' để thoát):\n> ")
#         if q.strip().lower() == "exit":
#             break

#         # 1. Lấy context từ retriever
#         candidates = retriever.retrieve(q, top_k=50)  # top_k lớn hơn để reranker có nhiều candidate

#         # 2. Rerank bằng cross-encoder
#         results = reranker.rerank(q, candidates, top_k=5)  # chỉ lấy top 5 sau rerank

#         # 3. Build prompt
#         context = "\n\n".join([r["content"] for r in results])
#         user_prompt = build_chat_prompt(context, q)

#         # 4. Gọi GPT hoặc Gemini
#         response_text = generate_answer(system_prompt, user_prompt, context, q)
 
        
#         # 5. In câu trả lời
#         print("\n--- Trả lời ---\n", console.print(Markdown(response_text)))

# if __name__ == "__main__":
#     Rag_pipline()
