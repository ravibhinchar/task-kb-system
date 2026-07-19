from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.models.document import Document
from app.schemas.document import DocumentOut
from app.services.document_service import save_upload
from app.services.activity_service import log_activity
from app.api.deps import get_current_user, require_role

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", response_model=DocumentOut, status_code=201)
def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin")),
):
    """Admin-only: upload a .txt or .pdf into the knowledge base. Text is
    extracted, chunked, and the semantic search index is rebuilt."""
    try:
        document = save_upload(db, file, uploaded_by=admin.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    log_activity(db, admin.id, "document_upload", f"Uploaded '{document.filename}' ({document.chunk_count} chunks)")
    return document


@router.get("", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    """Any authenticated user can browse what's in the knowledge base."""
    return db.query(Document).order_by(Document.uploaded_at.desc()).all()
