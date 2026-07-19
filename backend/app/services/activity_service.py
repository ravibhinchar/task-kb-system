from sqlalchemy.orm import Session

from app.models.activity_log import ActivityLog


def log_activity(db: Session, user_id: int | None, action: str, details: str = "") -> None:
    """Central helper so every route logs activity the same way.
    action is one of: login | task_update | document_upload | search
    """
    entry = ActivityLog(user_id=user_id, action=action, details=details)
    db.add(entry)
    db.commit()
