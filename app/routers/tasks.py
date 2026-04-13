from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional
import uuid

from app.database import get_db
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse, PaginatedTaskResponse
from app.crud import task as crud_task
from app.core.deps import get_current_active_user, require_admin
from app.models.user import User, UserRole
from app.models.task import TaskPriority, TaskStatus

router = APIRouter(prefix="/tasks", tags=["Tasks"])


# ── Endpoint 9: Create a task ─────────────────────────────────────────────────
@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    task_in: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Create a new task owned by the current user."""
    return crud_task.create_task(db, task_in, owner_id=current_user.id)


# ── Endpoint 10: List tasks (paginated) ───────────────────────────────────────
@router.get("/", response_model=PaginatedTaskResponse)
def list_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    List tasks belonging to the current user, with optional filtering by
    status/priority and pagination.
    """
    tasks, total = crud_task.get_tasks_for_user(
        db,
        owner_id=current_user.id,
        page=page,
        page_size=page_size,
        status=status,
        priority=priority,
    )
    return PaginatedTaskResponse(total=total, page=page, page_size=page_size, items=tasks)


# ── Endpoint 11: Get a single task ────────────────────────────────────────────
@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Retrieve a single task by ID (must belong to current user or admin)."""
    task = crud_task.get_task_by_id(db, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if task.owner_id != current_user.id and current_user.role != UserRole.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return task


# ── Endpoint 12: Update a task ────────────────────────────────────────────────
@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: uuid.UUID,
    task_in: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Update a task's fields (partial update supported)."""
    task = crud_task.get_task_by_id(db, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if task.owner_id != current_user.id and current_user.role != UserRole.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return crud_task.update_task(db, task, task_in)


# ── Endpoint 13 (bonus): Soft-delete a task ───────────────────────────────────
@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Soft-delete a task (sets is_deleted=True, data is preserved)."""
    task = crud_task.get_task_by_id(db, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if task.owner_id != current_user.id and current_user.role != UserRole.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    crud_task.soft_delete_task(db, task)


# ── Admin endpoint: view all tasks ────────────────────────────────────────────
@router.get("/admin/all", response_model=PaginatedTaskResponse)
def admin_list_all_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Admin: list all tasks from all users with pagination."""
    tasks, total = crud_task.get_all_tasks(db, page=page, page_size=page_size)
    return PaginatedTaskResponse(total=total, page=page, page_size=page_size, items=tasks)
