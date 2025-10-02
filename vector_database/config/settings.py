# settings.py
from pathlib import Path

# --- Xác định project root và data dir ---
# settings.py nằm ở: <project_root>/vector_database/config/settings.py
# parents[2] => project_root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Đặt DATA_DIR nằm trong vector_database/data (theo yêu cầu của bạn)
DATA_DIR = PROJECT_ROOT / "vector_database" / "data"

# --- Tạo đường dẫn persist cho Chroma & file BM25 ---
CHROMA_PERSIST_DIRECTORY = str(DATA_DIR / "chroma_db")
BM25_JSON_PATH = str(DATA_DIR / "bm25_corpus.json")

# --- Chunking / splitter ---
CHUNK_SIZE = 800
CHUNK_OVERLAP = 200

# --- Embedding model config ---
EMBEDDINGS_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384
EMBEDDING_BATCH_SIZE = 32
MAX_INPUT_TOKENS = 512

# --- Cross-encoder model config ---
CROSS_ENCODER_MODEL = "cross-encoder/ms-marco-TinyBERT-L-2-v2"


# --- Ingest behaviour ---
SUPPORTED_TEXT_EXT = [".txt", ".pdf", ".docx", ".html", ".md", ".pptx", ".xlsx", ".json", ".csv", ".epub"]

# --- BM25 / NLTK ---
NLTK_PUNKT = True
