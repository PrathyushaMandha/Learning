from datetime import datetime, timezone
from enum import Enum

from fastapi import FastAPI, HTTPException, Query, Response, status
from pydantic import BaseModel, ConfigDict, Field


class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class TaskCreate(BaseModel):
    title: str = Field(min_length=3, max_length=100, examples=["Learn FastAPI"])
    description: str | None = Field(
        default=None,
        max_length=500,
        examples=["Complete the Day 1 learning project"],
    )
    priority: Priority = Priority.medium


class TaskUpdate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    priority: Priority = Priority.medium
    completed: bool = False


class Task(TaskCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    completed: bool = False
    created_at: datetime


app = FastAPI(
    title="Day 1 Task Manager API",
    description=(
        "A beginner REST API covering HTTP methods, path and query parameters, "
        "request validation, response models, and OpenAPI documentation."
    ),
    version="1.0.0",
)

tasks: dict[int, Task] = {}
next_task_id = 1


@app.get("/", tags=["General"])
def read_root() -> dict[str, str]:
    return {
        "message": "Welcome to the Task Manager API",
        "docs": "/docs",
        "alternative_docs": "/redoc",
    }


@app.get("/tasks", response_model=list[Task], tags=["Tasks"])
def list_tasks(
    completed: bool | None = Query(
        default=None,
        description="Filter by completion status",
    ),
    priority: Priority | None = Query(
        default=None,
        description="Filter by priority",
    ),
    search: str | None = Query(
        default=None,
        min_length=1,
        description="Search task titles",
    ),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
) -> list[Task]:
    results = list(tasks.values())

    if completed is not None:
        results = [task for task in results if task.completed is completed]
    if priority is not None:
        results = [task for task in results if task.priority == priority]
    if search is not None:
        normalized_search = search.casefold()
        results = [
            task for task in results if normalized_search in task.title.casefold()
        ]

    return results[skip : skip + limit]


@app.get("/tasks/{task_id}", response_model=Task, tags=["Tasks"])
def get_task(task_id: int) -> Task:
    task = tasks.get(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} was not found",
        )
    return task


@app.post(
    "/tasks",
    response_model=Task,
    status_code=status.HTTP_201_CREATED,
    tags=["Tasks"],
)
def create_task(task_data: TaskCreate) -> Task:
    global next_task_id

    task = Task(
        id=next_task_id,
        created_at=datetime.now(timezone.utc),
        **task_data.model_dump(),
    )
    tasks[task.id] = task
    next_task_id += 1
    return task


@app.put("/tasks/{task_id}", response_model=Task, tags=["Tasks"])
def replace_task(task_id: int, task_data: TaskUpdate) -> Task:
    existing_task = tasks.get(task_id)
    if existing_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} was not found",
        )

    updated_task = Task(
        id=task_id,
        created_at=existing_task.created_at,
        **task_data.model_dump(),
    )
    tasks[task_id] = updated_task
    return updated_task


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Tasks"],
)
def delete_task(task_id: int) -> Response:
    if task_id not in tasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} was not found",
        )

    del tasks[task_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)

