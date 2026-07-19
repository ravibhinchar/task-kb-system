from typing import Optional

from sqlalchemy.orm import Session

from app.models.task import Task, TaskStatus
from app.models.user import User


def list_tasks(
    db: Session,
    current_user: User,
    status: Optional[TaskStatus] = None,
    assigned_to: Optional[int] = None,
):
    query = db.query(Task)

    if current_user.role.name != "admin":
        # Regular users only ever see their own tasks, regardless of what
        # assigned_to filter they pass — this is enforced server-side, not
        # just hidden in the UI.
        query = query.filter(Task.assigned_to == current_user.id)
    elif assigned_to is not None:
        query = query.filter(Task.assigned_to == assigned_to)

    if status is not None:
        query = query.filter(Task.status == status)

    return query.order_by(Task.created_at.desc()).all()
