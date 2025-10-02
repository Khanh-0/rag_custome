# text_loader.py
"""
Load documents from many file types.
Trên Windows chúng ta cố gắng detect encoding cho .txt để tránh UnicodeDecodeError.
"""
from pathlib import Path
from typing import List
import chardet

# Fallback Document import (langchain versions khác nhau)
try:
    from langchain_core.documents import Document
except Exception:
    try:
        from langchain.schema import Document
    except Exception:
        from dataclasses import dataclass
        @dataclass
        class Document:
            page_content: str
            metadata: dict = None

# Loaders: dùng langchain_community nếu có
try:
    from langchain_community.document_loaders import (
        TextLoader,
        PyPDFLoader,
        UnstructuredWordDocumentLoader,
        UnstructuredHTMLLoader,
        UnstructuredMarkdownLoader,
        UnstructuredPowerPointLoader,
        UnstructuredExcelLoader,
        JSONLoader,
        CSVLoader,
        UnstructuredEPubLoader,
    )
    _HAS_COMMUNITY_LOADERS = True
except Exception:
    _HAS_COMMUNITY_LOADERS = False

class DocumentLoader:
    def __init__(self, filepath: str):
        self.filepath = Path(filepath)

    def load(self) -> List[Document]:
        suffix = self.filepath.suffix.lower()

        # If community loaders available, use them for rich types
        if suffix == ".txt":
            # robust txt reading: detect encoding first
            raw = self.filepath.read_bytes()
            enc = chardet.detect(raw).get("encoding") or "utf-8"
            text = raw.decode(enc, errors="replace")
            # normalize Windows newlines
            text = text.replace("\r\n", "\n")
            return [Document(page_content=text, metadata={"source": str(self.filepath), "encoding": enc})]

        if not _HAS_COMMUNITY_LOADERS:
            # Fallback: try to read as text blob
            raw = self.filepath.read_bytes()
            enc = chardet.detect(raw).get("encoding") or "utf-8"
            text = raw.decode(enc, errors="replace").replace("\r\n", "\n")
            return [Document(page_content=text, metadata={"source": str(self.filepath), "encoding": enc})]

        # If we have community loaders, use specialized loaders
        if suffix == ".pdf":
            loader = PyPDFLoader(str(self.filepath))
        elif suffix in [".doc", ".docx"]:
            loader = UnstructuredWordDocumentLoader(str(self.filepath))
        elif suffix in [".html", ".htm"]:
            loader = UnstructuredHTMLLoader(str(self.filepath))
        elif suffix in [".md", ".markdown"]:
            loader = UnstructuredMarkdownLoader(str(self.filepath))
        elif suffix in [".ppt", ".pptx"]:
            loader = UnstructuredPowerPointLoader(str(self.filepath))
        elif suffix in [".xls", ".xlsx"]:
            loader = UnstructuredExcelLoader(str(self.filepath))
        elif suffix == ".json":
            loader = JSONLoader(file_path=str(self.filepath), jq_schema=".", text_content=False)
        elif suffix == ".csv":
            loader = CSVLoader(str(self.filepath))
        elif suffix == ".epub":
            loader = UnstructuredEPubLoader(str(self.filepath))
        else:
            # unsupported but attempt raw read
            raw = self.filepath.read_bytes()
            enc = chardet.detect(raw).get("encoding") or "utf-8"
            text = raw.decode(enc, errors="replace").replace("\r\n", "\n")
            return [Document(page_content=text, metadata={"source": str(self.filepath), "encoding": enc})]

        docs = loader.load()
        # Ensure metadata has source
        for d in docs:
            if not getattr(d, "metadata", None):
                d.metadata = {}
            d.metadata["source"] = str(self.filepath)
        return docs
