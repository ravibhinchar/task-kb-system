from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.schemas.document import SearchResponse
from app.services.search_service import semantic_search
from app.services.activity_service import log_activity
from app.api.deps import get_current_user

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=SearchResponse)
def search(
    q: str = Query(..., min_length=1, description="Natural-language search query"),
    top_k: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """AI-powered semantic search over the uploaded knowledge base.
    Available to both admin and user roles."""
    results = semantic_search(db, q, user_id=current_user.id, top_k=top_k)
    log_activity(db, current_user.id, "search", f"query='{q}' results={len(results)}")
    return SearchResponse(query=q, results=results)
