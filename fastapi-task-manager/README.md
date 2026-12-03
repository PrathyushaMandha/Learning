# Day 1 FastAPI Task Manager

A beginner-friendly REST API that manages tasks in memory. It demonstrates:

- FastAPI project setup
- REST resources and endpoint design
- `GET`, `POST`, `PUT`, and `DELETE`
- Path parameters and query parameters
- JSON request bodies and responses
- Pydantic models and automatic validation
- Status codes and error handling
- Swagger UI and OpenAPI

## 1. Setup

Open PowerShell in this project folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 2. Run the API

```powershell
python -m uvicorn app.main:app --reload
```

Open:

- API welcome page: http://127.0.0.1:8000/
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Raw OpenAPI schema: http://127.0.0.1:8000/openapi.json

Data is stored in memory, so tasks reset whenever the server restarts.

## 3. API Endpoints

| Method | Endpoint | Purpose | Concept |
|---|---|---|---|
| `GET` | `/tasks` | List tasks | Query parameters |
| `GET` | `/tasks/{task_id}` | Get one task | Path parameter |
| `POST` | `/tasks` | Create a task | Request body |
| `PUT` | `/tasks/{task_id}` | Replace a task | Path parameter + request body |
| `DELETE` | `/tasks/{task_id}` | Delete a task | Status code `204` |

### Query examples

```text
GET /tasks?completed=false
GET /tasks?priority=high
GET /tasks?search=fastapi
GET /tasks?skip=0&limit=5
GET /tasks?priority=high&completed=false
```

### Create request

```json
{
  "title": "Learn FastAPI",
  "description": "Complete the Day 1 project",
  "priority": "high"
}
```

### Update request

`PUT` replaces all user-editable task fields, so send the full representation:

```json
{
  "title": "Learn FastAPI",
  "description": "Day 1 completed",
  "priority": "high",
  "completed": true
}
```

## 4. How the Concepts Map to the Code

### REST API concepts

`Task` is the resource. URLs use nouns (`/tasks`) while HTTP methods describe
the action. The API uses standard status codes:

- `200 OK` for successful reads and updates
- `201 Created` after creation
- `204 No Content` after deletion
- `404 Not Found` for an unknown task ID
- `422 Unprocessable Entity` when request validation fails

### Path parameters

In `/tasks/{task_id}`, `task_id` identifies one resource. FastAPI converts it
to `int` and returns a validation error if it is not an integer.

### Query parameters

`completed`, `priority`, and `search` filter the collection. `skip` and `limit`
provide simple pagination. Constraints such as `ge=0` and `le=100` are
validated automatically.

### Pydantic models

- `TaskCreate` defines and validates creation input.
- `TaskUpdate` defines a complete replacement input.
- `Task` defines the response shape and adds server-controlled fields.
- `Priority` restricts priority to `low`, `medium`, or `high`.

These models also become schemas in the generated OpenAPI documentation.

### Request and response handling

FastAPI parses incoming JSON into Pydantic models. `response_model=Task`
documents and validates outgoing data. `HTTPException` produces structured
error responses.

## 5. Try It in Swagger UI

1. Start the server.
2. Open http://127.0.0.1:8000/docs.
3. Expand `POST /tasks`.
4. Select **Try it out**, enter JSON, and select **Execute**.
5. Copy the returned task ID.
6. Try the `GET`, `PUT`, and `DELETE` endpoints with that ID.
7. Enter invalid input, such as a two-character title, and inspect the `422`
   validation response.

Swagger UI is generated from `/openapi.json`; no separate documentation file
is required for the interactive API reference.

## 6. Run Tests

```powershell
python -m pytest
```

## 7. Practice Challenges

1. Add a `due_date` field using `datetime`.
2. Add a `PATCH` endpoint for partial updates.
3. Add sorting with a `sort_by` query parameter.
4. Reject duplicate task titles.
5. Replace the in-memory dictionary with SQLite in a future lesson.
