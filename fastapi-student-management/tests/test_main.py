from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


TEACHER_HEADERS = {"Authorization": "Bearer test-teacher-token"}
ADMIN_HEADERS = {"Authorization": "Bearer test-admin-token"}


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    settings = Settings(
        app_name="Test Student Management API",
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'test.db'}",
        teacher_token="test-teacher-token",
        admin_token="test-admin-token",
    )
    with TestClient(create_app(settings)) as test_client:
        yield test_client


def test_authentication_and_authorization(client: TestClient) -> None:
    assert client.get("/auth/me").status_code == 401

    me_response = client.get("/auth/me", headers=TEACHER_HEADERS)
    assert me_response.status_code == 200
    assert me_response.json() == {"username": "teacher", "role": "teacher"}

    create_response = client.post(
        "/students",
        headers=TEACHER_HEADERS,
        json={
            "name": "Ananya Rao",
            "email": "ananya@example.com",
            "course": "Python",
        },
    )
    student_id = create_response.json()["id"]

    forbidden_response = client.delete(
        f"/students/{student_id}",
        headers=TEACHER_HEADERS,
    )
    assert forbidden_response.status_code == 403

    delete_response = client.delete(
        f"/students/{student_id}",
        headers=ADMIN_HEADERS,
    )
    assert delete_response.status_code == 200
    assert delete_response.json()["message"] == (
        f"admin deleted student {student_id}"
    )


def test_async_database_crud_and_custom_exception(client: TestClient) -> None:
    create_response = client.post(
        "/students",
        headers=TEACHER_HEADERS,
        json={
            "name": "Vikram Singh",
            "email": "vikram@example.com",
            "course": "FastAPI",
        },
    )
    assert create_response.status_code == 201
    student = create_response.json()
    assert student["created_by"] == "teacher"

    list_response = client.get(
        "/students",
        headers=TEACHER_HEADERS,
        params={"course": "FastAPI"},
    )
    assert list_response.status_code == 200
    assert [item["name"] for item in list_response.json()] == ["Vikram Singh"]

    missing_response = client.get("/students/999", headers=TEACHER_HEADERS)
    assert missing_response.status_code == 404
    assert missing_response.json()["error"] == "student_not_found"
    assert missing_response.json()["path"] == "/students/999"


def test_duplicate_email_returns_conflict(client: TestClient) -> None:
    payload = {
        "name": "Meera Patel",
        "email": "meera@example.com",
        "course": "SQL",
    }
    response = client.post("/students", headers=TEACHER_HEADERS, json=payload)
    assert response.status_code == 201

    duplicate_response = client.post(
        "/students",
        headers=TEACHER_HEADERS,
        json={**payload, "name": "Another Meera"},
    )
    assert duplicate_response.status_code == 409
    assert duplicate_response.json()["detail"] == (
        "A student with this email already exists"
    )


def test_middleware_and_async_health_endpoint(client: TestClient) -> None:
    response = client.get("/health", headers={"X-Request-ID": "lesson-request"})

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
    assert response.headers["X-Request-ID"] == "lesson-request"
    assert float(response.headers["X-Process-Time-Ms"]) >= 0
