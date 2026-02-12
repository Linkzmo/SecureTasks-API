from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.task import Task


class TaskRepository:
    def create(self, db: Session, task: Task) -> Task:
        db.add(task)
        db.commit()
        db.refresh(task)
        return task

    def get_by_owner(self, db: Session, task_id: int, owner_id: int) -> Task | None:
        stmt = select(Task).where(Task.id == task_id, Task.owner_id == owner_id)
        return db.execute(stmt).scalars().first()

    def list_by_owner(self, db: Session, owner_id: int, skip: int, limit: int) -> list[Task]:
        stmt = (
            select(Task)
            .where(Task.owner_id == owner_id)
            .order_by(Task.id.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(db.execute(stmt).scalars().all())

    def update(self, db: Session, task: Task) -> Task:
        db.add(task)
        db.commit()
        db.refresh(task)
        return task

    def delete(self, db: Session, task: Task) -> None:
        db.delete(task)
        db.commit()
