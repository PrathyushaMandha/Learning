from fastapi.testclient import TestClient

from app.main import app, tasks


client = TestClient(app)


def setup_function() -> None:
    tasks.clear()


def test_task_crud_flow() -> None:
    create_response = client.post(
        "/tasks",
        json={
            "title": "Learn FastAPI",
            "description": "Build a Day 1 project",
            "priority": "high",
        },
    )
    assert create_response.status_code == 201
    task = create_response.json()
    task_id = task["id"]
    assert task["completed"] is False

    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.status_code == 200
    assert get_response.json()["title"] == "Learn FastAPI"

    update_response = client.put(
        f"/tasks/{task_id}",
        json={
            "title": "Learn FastAPI",
            "description": "Finished the project",
            "priority": "high",
            "completed": True,
        },
    )
    assert update_response.status_code == 200
    assert update_response.json()["completed"] is True

    delete_response = client.delete(f"/tasks/{task_id}")
    assert delete_response.status_code == 204
    assert client.get(f"/tasks/{task_id}").status_code == 404


def test_query_parameter_filters() -> None:
    client.post("/tasks", json={"title": "Learn FastAPI", "priority": "high"})
    client.post("/tasks", json={"title": "Read Python notes", "priority": "low"})

    response = client.get("/tasks", params={"priority": "high", "search": "fast"})

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Learn FastAPI"


def test_request_validation() -> None:
    response = client.post(
        "/tasks",
        json={"title": "No", "priority": "urgent"},
    )

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert {error["loc"][-1] for error in errors} == {"title", "priority"}


def test_openapi_schema_is_available() -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    assert schema["info"]["title"] == "Day 1 Task Manager API"
    assert "/tasks/{task_id}" in schema["paths"]

