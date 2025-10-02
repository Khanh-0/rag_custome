# text_splitter.py
"""
Intelligent text splitter with overlap and recursion.
Đã sửa các corner-case (Windows newlines, tránh infinite loop ở force_split).
"""
import re
import html
import emoji
from typing import List, Optional
from enum import Enum
from vector_database.config import settings

class SeparatorType(Enum):
    PARAGRAPH = "\n\n"
    LINE = "\n"
    SENTENCE = r"[\.!?]+"
    CLAUSE = r"[,;:]"
    WORD = " "
    CHARACTER = ""

class TextSplitter:
    def __init__(
        self,
        chunk_size: int = None,
        chunk_overlap: int = None,
        min_chunk_size: int = None,
        max_recursion_depth: int = 5,
    ):
        self.chunk_size = chunk_size or settings.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP
        self.min_chunk_size = min_chunk_size or max(50, self.chunk_size // 10)
        self.max_recursion_depth = max_recursion_depth

        self.separators = [
            SeparatorType.PARAGRAPH,
            SeparatorType.LINE,
            SeparatorType.SENTENCE,
            SeparatorType.CLAUSE,
            SeparatorType.WORD,
            SeparatorType.CHARACTER,
        ]

    def split_text(self, text: str) -> List[str]:
        text = self._clean_text(text)
        if not text:
            return []

        chunks = self._recursive_split(text, 0)
        final_chunks = self._add_overlap(chunks)
        return final_chunks

    def _recursive_split(self, text: str, depth: int) -> List[str]:
        if len(text) <= self.chunk_size:
            return [text] if text.strip() else []

        if depth >= self.max_recursion_depth:
            return self._force_split(text)

        for separator_type in self.separators:
            splits = self._split_by_separator(text, separator_type)
            if len(splits) > 1:
                result_chunks = []
                for split in splits:
                    if not split.strip():
                        continue
                    if len(split) > self.chunk_size:
                        sub_chunks = self._recursive_split(split, depth + 1)
                        result_chunks.extend(sub_chunks)
                    else:
                        result_chunks.append(split)
                merged_chunks = self._merge_small_chunks(result_chunks)
                return merged_chunks

        return self._force_split(text)

    def _split_by_separator(self, text: str, separator_type: SeparatorType) -> List[str]:
        if separator_type == SeparatorType.PARAGRAPH:
            return re.split(r"\n\s*\n", text)
        elif separator_type == SeparatorType.LINE:
            return text.split("\n")
        elif separator_type == SeparatorType.SENTENCE:
            splits = re.split(r"([\.!?]+)", text)
            result = []
            for i in range(0, len(splits) - 1, 2):
                sentence = splits[i]
                if i + 1 < len(splits):
                    sentence += splits[i + 1]
                if sentence.strip():
                    result.append(sentence.strip())
            if len(splits) % 2 == 1 and splits[-1].strip():
                result.append(splits[-1].strip())
            return result
        elif separator_type == SeparatorType.CLAUSE:
            splits = re.split(r"([,;:])", text)
            result = []
            for i in range(0, len(splits) - 1, 2):
                clause = splits[i]
                if i + 1 < len(splits):
                    clause += splits[i + 1]
                if clause.strip():
                    result.append(clause.strip())
            if len(splits) % 2 == 1 and splits[-1].strip():
                result.append(splits[-1].strip())
            return result
        elif separator_type == SeparatorType.WORD:
            return text.split(' ')
        else:
            return list(text)

    def _force_split(self, text: str) -> List[str]:
        chunks = []
        start = 0
        L = len(text)

        while start < L:
            end = start + self.chunk_size

            if end < L:
                best_break = end
                search_start = max(start, end - 100)
                search_end = min(L, end + 100)
                for i in range(search_start, search_end):
                    if text[i] in '\n\t ':
                        if abs(i - end) < abs(best_break - end):
                            best_break = i
                # avoid infinite loop
                if best_break <= start:
                    best_break = min(L, start + self.chunk_size)
                end = best_break

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            start = end

        return chunks

    def _merge_small_chunks(self, chunks: List[str]) -> List[str]:
        if not chunks:
            return []
        result = []
        current_chunk = chunks[0]
        for i in range(1, len(chunks)):
            next_chunk = chunks[i]
            if (len(current_chunk) < self.min_chunk_size and
                    len(current_chunk) + len(next_chunk) + 1 <= self.chunk_size):
                current_chunk = current_chunk + " " + next_chunk
            else:
                result.append(current_chunk)
                current_chunk = next_chunk
        result.append(current_chunk)
        return result

    def _add_overlap(self, chunks: List[str]) -> List[str]:
        if len(chunks) <= 1 or self.chunk_overlap <= 0:
            return chunks
        overlapped_chunks = []
        for i, chunk in enumerate(chunks):
            if i == 0:
                overlapped_chunks.append(chunk)
            else:
                prev_chunk = chunks[i - 1]
                overlap = self._get_overlap_text(prev_chunk)
                if overlap and len(overlap) + len(chunk) + 1 <= int(self.chunk_size * 1.1):
                    overlapped_chunks.append(overlap + " " + chunk)
                else:
                    overlapped_chunks.append(chunk)
        return overlapped_chunks

    def _get_overlap_text(self, text: str) -> str:
        if len(text) <= self.chunk_overlap:
            return text
        overlap_text = text[-self.chunk_overlap:]
        for i, char in enumerate(overlap_text):
            if char in ' \n\t.,;:!?':
                return overlap_text[i:].strip()
        return overlap_text

    def _clean_text(self, text: str) -> str:
        if not text:
            return ""
        text = text.replace('\r\n', '\n')
        text = html.unescape(text)
        text = emoji.replace_emoji(text, replace=" ")
        text = re.sub(r'[ \t]+', ' ', text)
        text = re.sub(r'\n[ \t]*\n', '\n\n', text)
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r'[^\w\s\.\,\;\:\!\?\-\(\)\n]', ' ', text, flags=re.UNICODE)
        return text.strip()

class DocumentProcessor:
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        self.text_splitter = TextSplitter(chunk_size, chunk_overlap)

    def process_file(self, file_path: str, source_name: str = None) -> List[dict]:
        try:
            encodings = ['utf-16le', 'utf-8', 'utf-16', 'cp1252', 'cp1258']
            content = None
            used_encoding = None
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    used_encoding = encoding
                    break
                except Exception:
                    continue
            if content is None:
                # last resort: read bytes and decode replace
                with open(file_path, 'rb') as f:
                    raw = f.read()
                used_encoding = chardet.detect(raw).get("encoding") or "utf-8"
                content = raw.decode(used_encoding, errors='replace')

            chunks = self.text_splitter.split_text(content)
            source_name = source_name or file_path
            processed_chunks = []
            for i, chunk in enumerate(chunks):
                chunk_stats = self._analyze_chunk(chunk)
                chunk_data = {
                    'id': f"{Path(source_name).stem}_chunk_{i:04d}",
                    'content': chunk,
                    'source': source_name,
                    'chunk_index': i,
                    'metadata': {
                        'file_path': file_path,
                        'encoding_used': used_encoding,
                        'chunk_size': len(chunk),
                        'word_count': chunk_stats['word_count'],
                        'sentence_count': chunk_stats['sentence_count'],
                        'total_chunks': len(chunks),
                        'completeness_score': chunk_stats['completeness_score']
                    }
                }
                processed_chunks.append(chunk_data)
            return processed_chunks
        except Exception as e:
            raise Exception(f"file lỗi {file_path}: {str(e)}")

    def process_text(self, text: str, source_name: str) -> List[dict]:
        chunks = self.text_splitter.split_text(text)
        processed_chunks = []
        for i, chunk in enumerate(chunks):
            chunk_stats = self._analyze_chunk(chunk)
            chunk_data = {
                'id': f"{source_name}_chunk_{i:04d}",
                'content': chunk,
                'source': source_name,
                'chunk_index': i,
                'metadata': {
                    'chunk_size': len(chunk),
                    'word_count': chunk_stats['word_count'],
                    'sentence_count': chunk_stats['sentence_count'],
                    'total_chunks': len(chunks),
                    'completeness_score': chunk_stats['completeness_score']
                }
            }
            processed_chunks.append(chunk_data)
        return processed_chunks

    def _analyze_chunk(self, chunk: str) -> dict:
        word_count = len(chunk.split())
        sentences = re.split(r'[\.!?]+', chunk)
        sentence_count = len([s for s in sentences if s.strip()])
        completeness_score = 0.0
        if chunk and chunk[0].isupper():
            completeness_score += 0.3
        if chunk and chunk[-1] in '.!?':
            completeness_score += 0.3
        if word_count >= 10:
            completeness_score += 0.2
        if sentence_count > 0 and word_count / sentence_count > 3:
            completeness_score += 0.2
        return {
            'word_count': word_count,
            'sentence_count': sentence_count,
            'completeness_score': round(completeness_score, 2)
        }
