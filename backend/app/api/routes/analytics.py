from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.schemas.analytics import AnalyticsResponse
from app.services.analytics_service import get_analytics
from app.api.deps import require_role

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("", response_model=AnalyticsResponse)
def analytics(db: Session = Depends(get_db), _admin: User = Depends(require_role("admin"))):
    """Admin-only dashboard: total tasks, completed vs pending, most searched queries."""
    return get_analytics(db)
