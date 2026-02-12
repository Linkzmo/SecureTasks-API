from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.api.deps import get_db
from app.db.base import Base
from app.main import app


@pytest.fixture()
def client(tmp_path) -> Generator[TestClient, None, None]:
    db_file = tmp_path / "test.db"
    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
    )
    testing_session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db() -> Generator[Session, None, None]:
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def register_user(client: TestClient, email: str, password: str = "12345678") -> dict:
    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password},
    )
    assert response.status_code == 201
    return response.json()


def login_user(client: TestClient, email: str, password: str = "12345678") -> str:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_register(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "register@example.com", "password": "12345678"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "register@example.com"
    assert body["is_active"] is True
    assert "id" in body


def test_login(client: TestClient) -> None:
    register_user(client, "login@example.com")

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "login@example.com", "password": "12345678"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert "access_token" in body


def test_tasks_access_without_token_returns_401(client: TestClient) -> None:
    response = client.get("/api/v1/tasks")

    assert response.status_code == 401
    body = response.json()
    assert body["error"]["code"] == "AUTH_REQUIRED"


def test_tasks_access_with_token_returns_200(client: TestClient) -> None:
    register_user(client, "authorized@example.com")
    token = login_user(client, "authorized@example.com")

    response = client.get("/api/v1/tasks", headers=auth_headers(token))

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_and_list_tasks_only_from_logged_user(client: TestClient) -> None:
    register_user(client, "user1@example.com")
    token_1 = login_user(client, "user1@example.com")

    register_user(client, "user2@example.com")
    token_2 = login_user(client, "user2@example.com")

    response_create_1 = client.post(
        "/api/v1/tasks",
        json={"title": "Task user 1", "description": "A"},
        headers=auth_headers(token_1),
    )
    response_create_2 = client.post(
        "/api/v1/tasks",
        json={"title": "Task user 2", "description": "B"},
        headers=auth_headers(token_2),
    )

    assert response_create_1.status_code == 201
    assert response_create_2.status_code == 201

    response_list = client.get("/api/v1/tasks", headers=auth_headers(token_1))
    assert response_list.status_code == 200
    body = response_list.json()
    assert len(body) == 1
    assert body[0]["title"] == "Task user 1"
