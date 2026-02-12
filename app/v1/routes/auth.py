from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.errors import api_error
from app.schemas.auth import UserCreate, UserOut, TokenOut
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])
service = AuthService()


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    try:
        return service.register(db, payload)
    except ValueError as e:
        if str(e) == "EMAIL_IN_USE":
            raise api_error(409, "EMAIL_IN_USE", "Email already in use")
        raise


@router.post("/login", response_model=TokenOut)
def login(payload: UserCreate, db: Session = Depends(get_db)):
    try:
        token = service.login(db, payload.email, payload.password)
        return TokenOut(access_token=token)
    except ValueError:
        raise api_error(401, "INVALID_CREDENTIALS", "Invalid credentials")
