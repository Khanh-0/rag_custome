# text_cleaner.py
"""
Clean text before splitting.
Bao gồm fallback import Document để tương thích nhiều phiên bản langchain.
"""
import re
from typing import List, Union

# Fallback Document import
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

class TextCleaner:
    @staticmethod
    def clean(docs: List[Union[Document, str]]) -> List[Document]:
        cleaned_docs = []

        for doc in docs:
            if isinstance(doc, Document):
                text = doc.page_content or ""
                metadata = doc.metadata or {}
            else:
                text = doc or ""
                metadata = {}

            # Loại bớt header văn bản luật phổ biến
            text = re.sub(r"(QUỐC HỘI|CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM|Độc lập - Tự do - Hạnh phúc)", "", text, flags=re.IGNORECASE)
            # Chuẩn hoá nhiều space/newline
            text = re.sub(r"\s+", " ", text).strip()
            # Đưa "Điều x" / "CHƯƠNG" lên dòng mới nếu cần
            text = re.sub(r"(Điều\s+\d+\.?)", r"\n\1", text)
            text = re.sub(r"(CHƯƠNG\s+[IVXLC]+)", r"\n\1", text, flags=re.IGNORECASE)

            # Loại control characters (non-printable)
            text = re.sub(r'[\x00-\x1F\x7F]+', ' ', text)
            # Giữ Unicode tiếng Việt (phạm vi chữ)
            text = re.sub(r'[^ \wÀ-ỹà-ỹ0-9\.\,\;\:\!\?\-\(\)\n]', ' ', text, flags=re.UNICODE)

            cleaned_docs.append(Document(page_content=text.strip(), metadata=metadata))

        return cleaned_docs
