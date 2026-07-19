"""Utilities to pull raw text out of uploaded files and split it into chunks
suitable for embedding."""
from __future__ import annotations

from typing import List
from pypdf import PdfReader


def extract_text(file_path: str, file_type: str) -> str:
    if file_type == "pdf":
        reader = PdfReader(file_path)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)
    # txt (and anything else we just read as plain text)
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def chunk_text(text: str, chunk_size: int = 180, overlap: int = 40) -> List[str]:
    """Word-based sliding-window chunking with overlap, so semantic context
    isn't cut off at arbitrary boundaries."""
    words = text.split()
    if not words:
        return []

    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end]).strip()
        if chunk:
            chunks.append(chunk)
        if end == len(words):
            break
        start = end - overlap  # overlap for continuity between chunks
    return chunks
