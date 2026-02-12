from sqlalchemy.orm import Session
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate
from app.repositories.task_repo import TaskRepository


class TaskService:
    def __init__(self) -> None:
        self.repo = TaskRepository()

    def create(self, db: Session, data: TaskCreate, owner_id: int) -> Task:
        task = Task(title=data.title, description=data.description, owner_id=owner_id)
        return self.repo.create(db, task)

    def list(self, db: Session, owner_id: int, skip: int, limit: int) -> list[Task]:
        return self.repo.list_by_owner(db, owner_id, skip, limit)

    def get_or_404(self, db: Session, task_id: int, owner_id: int) -> Task:
        task = self.repo.get_by_owner(db, task_id, owner_id)
        if not task:
            raise ValueError("TASK_NOT_FOUND")
        return task

    def update(self, db: Session, task_id: int, owner_id: int, data: TaskUpdate) -> Task:
        task = self.get_or_404(db, task_id, owner_id)
        if data.title is not None:
            task.title = data.title
        if data.description is not None:
            task.description = data.description
        if data.is_done is not None:
            task.is_done = data.is_done
        return self.repo.update(db, task)

    def delete(self, db: Session, task_id: int, owner_id: int) -> None:
        task = self.get_or_404(db, task_id, owner_id)
        self.repo.delete(db, task)
