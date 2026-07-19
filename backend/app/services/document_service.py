import os
import shutil
import uuid

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.utils.text_extraction import extract_text, chunk_text
from app.services.embedding_service import embedding_service

ALLOWED_TYPES = {"pdf", "txt"}


def _file_type_from_name(filename: str) -> str:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext


def save_upload(db: Session, file: UploadFile, uploaded_by: int) -> Document:
    file_type = _file_type_from_name(file.filename)
    if file_type not in ALLOWED_TYPES:
        raise ValueError(f"Unsupported file type '.{file_type}'. Only .pdf and .txt are allowed.")

    os.makedirs(settings.upload_dir, exist_ok=True)
    stored_name = f"{uuid.uuid4().hex}_{file.filename}"
    dest_path = os.path.join(settings.upload_dir, stored_name)

    with open(dest_path, "wb") as out:
        shutil.copyfileobj(file.file, out)

    document = Document(
        filename=file.filename,
        filepath=dest_path,
        file_type=file_type,
        uploaded_by=uploaded_by,
        chunk_count=0,
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    # Extract + chunk text, persist chunks (vector_index assigned during rebuild)
    text = extract_text(dest_path, file_type)
    pieces = chunk_text(text)
    for piece in pieces:
        db.add(DocumentChunk(document_id=document.id, chunk_text=piece, vector_index=-1))
    document.chunk_count = len(pieces)
    db.commit()

    rebuild_index(db)
    return document


def rebuild_index(db: Session) -> None:
    """Re-fit embeddings + FAISS index over every chunk currently in the DB,
    and re-sync each chunk's vector_index to match its position in the index."""
    all_chunks = db.query(DocumentChunk).order_by(DocumentChunk.id.asc()).all()
    texts = [c.chunk_text for c in all_chunks]

    embedding_service.rebuild(texts)

    for i, chunk in enumerate(all_chunks):
        chunk.vector_index = i
    db.commit()
