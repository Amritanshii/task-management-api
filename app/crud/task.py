from sqlalchemy.orm import Session
from typing import Optional, List, Tuple
from app.models.task import Task
from app.models.user import User, UserRole
from app.schemas.task import TaskCreate, TaskUpdate
import uuid


def create_task(db: Session, task_in: TaskCreate, owner_id: uuid.UUID) -> Task:
    task = Task(
        title=task_in.title,
        description=task_in.description,
        priority=task_in.priority,
        status=task_in.status,
        due_date=task_in.due_date,
        owner_id=owner_id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_task_by_id(db: Session, task_id: uuid.UUID) -> Optional[Task]:
    return db.query(Task).filter(Task.id == task_id, Task.is_deleted == False).first()


def get_tasks_for_user(
    db: Session,
    owner_id: uuid.UUID,
    page: int = 1,
    page_size: int = 20,
    status: Optional[str] = None,
    priority: Optional[str] = None,
) -> Tuple[List[Task], int]:
    query = db.query(Task).filter(Task.owner_id == owner_id, Task.is_deleted == False)

    if status:
        query = query.filter(Task.status == status)
    if priority:
        query = query.filter(Task.priority == priority)

    total = query.count()
    tasks = query.order_by(Task.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return tasks, total


def get_all_tasks(
    db: Session,
    page: int = 1,
    page_size: int = 20,
) -> Tuple[List[Task], int]:
    query = db.query(Task).filter(Task.is_deleted == False)
    total = query.count()
    tasks = query.order_by(Task.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return tasks, total


def update_task(db: Session, task: Task, task_in: TaskUpdate) -> Task:
    update_data = task_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


def soft_delete_task(db: Session, task: Task) -> Task:
    task.is_deleted = True
    db.commit()
    db.refresh(task)
    return task
