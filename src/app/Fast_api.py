# src/app/Fast_api.py
import sys, os
# nếu bạn cần import file ở folder cha, giữ sys.path hack (tạm)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import logging

# import hàm từ file demo của bạn
from demo_query import init_rag_pipline, rag_pipline  # giữ tên nếu file bạn là vậy

log = logging.getLogger("uvicorn.error")

app = FastAPI(title="RAG API")

# CORS: cho phép React dev server (vite) gọi
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],  # thêm origin khác nếu cần
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Khởi tạo retriever + prompt một lần lúc start
try:
    retriever, system_prompt = init_rag_pipline()
    log.info("RAG retriever initialized.")
except Exception as e:
    log.exception("Failed to init RAG pipeline: %s", e)
    # Nếu không muốn crash, bạn có thể set retriever = None và trả lỗi khi gọi API
    retriever, system_prompt = None, None

@app.post("/ask")
async def ask(request: Request):
    if retriever is None:
        raise HTTPException(status_code=500, detail="Retriever not initialized")

    data = await request.json()
    query = data.get("query", "")
    if not query:
        raise HTTPException(status_code=400, detail="Missing 'query' in request body")

    try:
        # Nếu rag_pipline là sync function, gọi trong threadpool để tránh block event loop
        # Nếu nó là async thì await trực tiếp. Ở đây giả sử sync.
        from asyncio import get_running_loop
        loop = get_running_loop()
        answer = await loop.run_in_executor(None, rag_pipline, query, retriever, system_prompt)
        return {"answer": answer}
    except Exception as e:
        log.exception("Error while handling /ask: %s", e)
        raise HTTPException(status_code=500, detail="Internal error")

# --- (tùy chọn) Serve React production build ---
# Nếu bạn build React (npm run build) vào folder ../rag-chat-ui/dist, bạn có thể mount
build_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../rag-chat-ui/dist"))
if os.path.isdir(build_dir):
    app.mount("/", StaticFiles(directory=build_dir, html=True), name="frontend")
    log.info("Mounted React build from %s", build_dir)
else:
    log.info("React build not found at %s (skip mounting).", build_dir)

# Nếu chạy trực tiếp file này
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)
