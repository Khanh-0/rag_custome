# ingest_pipeline.py
"""
Ingest pipeline chính:
- Quét folder input
- Load -> Clean -> Split -> Embed
- Lưu embeddings vào Chroma (persistent)
- Build BM25 in-memory và persist corpus sang bm25_corpus.json
File này đã sử dụng settings.DATA_DIR, settings.CHROMA_PERSIST_DIRECTORY, settings.BM25_JSON_PATH
"""
import os
import json
import argparse
from pathlib import Path
import traceback

from vector_database.config import settings
from vector_database.ingest.text_loader import DocumentLoader
from vector_database.ingest.text_cleaner import TextCleaner
from vector_database.ingest.text_splitter import DocumentProcessor
from vector_database.embedding.embedding import EmbeddingModel
from vector_database.store.chroma_store import ChromaStore
from vector_database.store.bm25_index import BM25Index

def ensure_data_dirs():
    data_dir = Path(settings.DATA_DIR)
    chroma_dir = Path(settings.CHROMA_PERSIST_DIRECTORY)
    if not data_dir.exists():
        data_dir.mkdir(parents=True, exist_ok=True)
    if not chroma_dir.exists():
        chroma_dir.mkdir(parents=True, exist_ok=True)
    return data_dir, chroma_dir

def ingest_folder(input_folder: str, persist_dir: str = None, rebuild: bool = False):
    input_folder = Path(input_folder)
    if not input_folder.exists():
        raise FileNotFoundError(f"Input folder không tồn tại: {input_folder}")

    # ensure data dirs inside project
    data_dir, chroma_dir = ensure_data_dirs()

    # choose chroma persist dir: arg overrides settings
    chroma_persist = Path(persist_dir) if persist_dir else Path(settings.CHROMA_PERSIST_DIRECTORY)
    chroma_persist = chroma_persist.resolve()

    print(f"[ingest] Project root data dir: {data_dir}")
    print(f"[ingest] Chroma persist dir: {chroma_persist}")

    # init components
    chroma = ChromaStore(persist_dir=str(chroma_persist))
    bm25 = BM25Index()
    embedder = EmbeddingModel()
    processor = DocumentProcessor()

    all_chunks = []

    # Walk input folder
    print(f"[ingest] Quét thư mục: {input_folder} ...")
    for root, _, files in os.walk(input_folder):
        for fname in files:
            # skip hidden/system files
            if fname.startswith("."):
                continue
            fpath = Path(root) / fname
            try:
                loader = DocumentLoader(str(fpath))
                docs = loader.load()
                if not docs:
                    continue
                cleaned = TextCleaner.clean(docs)
                for doc in cleaned:
                    # determine a source name
                    src = None
                    try:
                        src = doc.metadata.get("source") if getattr(doc, "metadata", None) else None
                    except Exception:
                        src = None
                    src = src or Path(fpath).stem
                    chunks = processor.process_text(doc.page_content or "", source_name=src)
                    for c in chunks:
                        all_chunks.append(c)
                print(f"  + {fpath.name} -> {len(cleaned)} doc(s), total chunks so far: {len(all_chunks)}")
            except Exception as e:
                print(f"  ! Lỗi load {fpath}: {e}")
                traceback.print_exc()

    if not all_chunks:
        print("[ingest] Không tìm thấy chunk nào để ingest. Kết thúc.")
        return

    # Prepare lists
    texts = [c['content'] for c in all_chunks]
    ids = [c['id'] for c in all_chunks]
    metadatas = [c['metadata'] for c in all_chunks]

    # Create embeddings in batches
    print(f"[ingest] Tổng chunks: {len(texts)}. Bắt đầu tạo embedding (batch_size={embedder.batch_size}) ...")
    embeddings = embedder.create_embeddings_batch(texts)

    # Save to Chroma
    print("[ingest] Lưu vào ChromaDB ...")
    try:
        chroma.add(ids=ids, embeddings=embeddings, metadatas=metadatas, documents=texts)
        print("[ingest] Lưu vào Chroma thành công.")
    except Exception as e:
        print(f"[ingest] Lỗi khi lưu vào Chroma: {e}")
        traceback.print_exc()

    # Build BM25 and persist corpus JSON
    print("[ingest] Build BM25 index ...")
    docs_for_bm25 = [{"id": all_chunks[i]['id'], "content": texts[i]} for i in range(len(texts))]
    try:
        bm25.build(docs_for_bm25)
        print("[ingest] BM25 build xong.")
    except Exception as e:
        print(f"[ingest] Lỗi khi build BM25: {e}")
        traceback.print_exc()

    # Persist BM25 corpus file to settings.BM25_JSON_PATH
    bm25_path = Path(settings.BM25_JSON_PATH)
    try:
        bm25_path.parent.mkdir(parents=True, exist_ok=True)
        with open(bm25_path, "w", encoding="utf-8") as fh:
            json.dump(docs_for_bm25, fh, ensure_ascii=False, indent=2)
        print(f"[ingest] Lưu BM25 corpus sang: {bm25_path}")
    except Exception as e:
        print(f"[ingest] Lỗi khi lưu bm25_corpus.json: {e}")
        traceback.print_exc()

    print("[ingest] Hoàn tất ingest. Bạn có thể dùng demo_query.py để truy vấn hybrid (BM25 + vector).")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest documents into Chroma + BM25")
    parser.add_argument("--input", "-i", required=True, help="Folder chứa tài liệu (absolute hoặc relative)")
    parser.add_argument("--persist", "-p", default=None, help="(optional) thư mục persist cho Chroma (override settings)")
    parser.add_argument("--rebuild", action="store_true", help="(tương lai) nếu muốn rebuild incremental behavior")
    args = parser.parse_args()

    ingest_folder(args.input, args.persist, args.rebuild)
