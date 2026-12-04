# Student Management API

This project uses a practical **student list** example to teach:

- dependency injection
- middleware
- exception handling
- `async`/`await`
- authentication and authorization
- SQLAlchemy database integration
- configuration and environment variables

Teachers can add, view, and filter students. Only administrators can delete
students.

## Run the application

```powershell
cd C:\Users\PrathyushaMandha\Desktop\Learning\fastapi-student-management
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs and select **Authorize**.

- Teacher token: `teacher-token`
- Administrator token: `admin-token`

These simple tokens are for learning only, not production use.

## Endpoints

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| `GET` | `/health` | Public | Async health check |
| `GET` | `/auth/me` | Teacher/admin | Show the logged-in user |
| `GET` | `/students` | Teacher/admin | List students |
| `GET` | `/students?course=Python` | Teacher/admin | Filter by course |
| `GET` | `/students/{id}` | Teacher/admin | Get one student |
| `POST` | `/students` | Teacher/admin | Add a student |
| `DELETE` | `/students/{id}` | Admin only | Delete a student |

Example student:

```json
{
  "name": "Ananya Rao",
  "email": "ananya@example.com",
  "course": "FastAPI"
}
```

## How the topics are used

### Dependency injection

FastAPI injects the authenticated user and an async SQLAlchemy database
session into each protected endpoint. The session dependency uses `yield`, so
the session is closed after every request.

### Middleware

Middleware runs around every request and adds `X-Request-ID` and
`X-Process-Time-Ms` headers to each response.

### Exception handling

An unknown student raises `StudentNotFoundError`. A registered exception
handler converts it into a consistent `404` response. A duplicate email is
converted from a database `IntegrityError` to `409 Conflict`.

### Async/await

Routes use `async def`, and SQLAlchemy database operations are awaited. The
application uses the `aiosqlite` async database driver.

### Authentication and authorization

`OAuth2PasswordBearer` reads the Bearer token. The token identifies either a
teacher or administrator. A separate dependency checks the admin role before
allowing deletion.

### SQLAlchemy

The `Student` model maps to a SQLite `students` table containing name, email,
course, creator, and creation time. The email column is unique.

### Configuration

`pydantic-settings` reads these values from `.env`:

| Variable | Meaning |
|---|---|
| `APP_NAME` | Application and Swagger title |
| `DATABASE_URL` | Async SQLAlchemy database URL |
| `TEACHER_TOKEN` | Teacher authentication token |
| `ADMIN_TOKEN` | Administrator authentication token |
| `DEBUG` | Debug output setting |

The `.env` file is ignored by Git. Never commit real secrets.

## Run tests

```powershell
python -m pytest
```
