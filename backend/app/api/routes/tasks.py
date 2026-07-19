from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.models.task import Task, TaskStatus
from app.schemas.task import TaskCreate, TaskOut, TaskUpdateStatus
from app.services.task_service import list_tasks
from app.services.activity_service import log_activity
from app.api.deps import get_current_user, require_role

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskOut, status_code=201)
def create_task(
    payload: TaskCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin")),
):
    """Admin-only: create and assign a task to a user."""
    assignee = db.query(User).filter(User.id == payload.assigned_to).first()
    if not assignee:
        raise HTTPException(status_code=400, detail="assigned_to must be a valid user id")

    task = Task(
        title=payload.title,
        description=payload.description,
        assigned_to=payload.assigned_to,
        created_by=admin.id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    log_activity(db, admin.id, "task_update", f"Created task #{task.id} assigned to user {assignee.id}")
    return task


@router.get("", response_model=list[TaskOut])
def get_tasks(
    status: Optional[TaskStatus] = Query(None, description="Filter by status: pending | completed"),
    assigned_to: Optional[int] = Query(None, description="Admin only: filter by assignee user id"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Dynamic filtering API — supports /tasks?status=completed and
    /tasks?assigned_to=1 (assigned_to is admin-only; regular users always
    see only their own tasks)."""
    return list_tasks(db, current_user, status=status, assigned_to=assigned_to)


@router.patch("/{task_id}/status", response_model=TaskOut)
def update_task_status(
    task_id: int,
    payload: TaskUpdateStatus,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Users update the status of tasks assigned to them (Pending -> Completed).
    Admins may update any task."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if current_user.role.name != "admin" and task.assigned_to != current_user.id:
        raise HTTPException(status_code=403, detail="You can only update tasks assigned to you")

    task.status = payload.status
    db.commit()
    db.refresh(task)
    log_activity(db, current_user.id, "task_update", f"Task #{task.id} status -> {payload.status.value}")
    return task
