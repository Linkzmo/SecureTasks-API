from sqlalchemy.orm import Session
from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.schemas.auth import UserCreate
from app.core.security import hash_password, verify_password, create_access_token
from app.core.config import settings

class AuthService:
    def __init__(self) -> None:
        self.repo = UserRepository()

    def register(self, db: Session, data: UserCreate) -> User:
        if self.repo.get_by_email(db, data.email):
            raise ValueError("EMAIL_IN_USE")
        user = User(email=data.email, hashed_password=hash_password(data.password))
        return self.repo.create(db, user)

    def login(self, db: Session, email: str, password: str) -> str:
        user = self.repo.get_by_email(db, email)
        if not user or not verify_password(password, user.hashed_password):
            raise ValueError("INVALID_CREDENTIALS")
        return create_access_token(subject=str(user.id), minutes=settings.access_token_exp_minutes)
