import io
import re
from typing import List, Optional

import PyPDF2
from sentence_transformers import SentenceTransformer

import backend.db as db

_embedding_model = None


def get_embedding_model() -> SentenceTransformer:
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedding_model


def split_text_to_chunks(text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
    text = re.sub(r"\s+", " ", text).strip()
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks or [text]


def extract_text_from_file(file_bytes: bytes, filename: str) -> str:
    filename = filename.lower()
    if filename.endswith(".pdf"):
        reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n\n".join(pages).strip()

    try:
        return file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return file_bytes.decode("latin-1", errors="ignore")


def create_embeddings(text_chunks: List[str]) -> List[list]:
    model = get_embedding_model()
    embeddings = model.encode(text_chunks, convert_to_numpy=True, show_progress_bar=False)
    return [chunk.astype(float).tolist() for chunk in embeddings]


def ingest_document(title: str, content: str, source: str) -> int:
    document_id = db.store_document(title, content, source)
    chunks = split_text_to_chunks(content)
    embeddings = create_embeddings(chunks)
    for chunk_id, (chunk_text, vector) in enumerate(zip(chunks, embeddings)):
        db.store_embedding(document_id, chunk_id, chunk_text, vector)
    return len(chunks)


def ingest_uploaded_file(file_bytes: bytes, filename: str) -> Optional[int]:
    content = extract_text_from_file(file_bytes, filename)
    if not content.strip():
        return None
    return ingest_document(filename, content, source="upload")


def ingest_text(paste_text: str) -> int:
    return ingest_document("Pasted text", paste_text, source="paste")
