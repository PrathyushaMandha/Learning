import asyncio
import time
import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.auth import AdminUser, CurrentUser
from app.config import Settings, get_settings
from app.database import DatabaseSession, create_database
from app.exceptions import StudentNotFoundError, student_not_found_handler
from app.models import Base, Student
from app.schemas import Message, StudentCreate, StudentResponse, User


def create_app(settings: Settings | None = None) -> FastAPI:
    app_settings = settings or get_settings()
    engine, session_factory = create_database(app_settings)

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        yield
        await engine.dispose()

    application = FastAPI(
        title=app_settings.app_name,
        description=(
            "Manage a student list while learning dependencies, middleware, "
            "exceptions, async code, security, SQLAlchemy, and settings."
        ),
        version="2.0.0",
        debug=app_settings.debug,
        lifespan=lifespan,
    )
    application.state.settings = app_settings
    application.state.session_factory = session_factory
    application.add_exception_handler(
        StudentNotFoundError,
        student_not_found_handler,
    )

    @application.middleware("http")
    async def add_request_metadata(
        request: Request,
        call_next,
    ) -> Response:
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        started_at = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - started_at) * 1000
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
        return response

    @application.get("/", tags=["General"])
    async def read_root() -> dict[str, str]:
        return {"message": f"Welcome to {app_settings.app_name}", "docs": "/docs"}

    @application.get("/health", tags=["General"])
    async def health_check() -> dict[str, str]:
        await asyncio.sleep(0)
        return {"status": "healthy"}

    @application.get("/auth/me", response_model=User, tags=["Authentication"])
    async def read_current_user(current_user: CurrentUser) -> User:
        return current_user

    @application.get(
        "/students",
        response_model=list[StudentResponse],
        tags=["Students"],
    )
    async def list_students(
        current_user: CurrentUser,
        session: DatabaseSession,
        course: str | None = None,
    ) -> list[Student]:
        statement = select(Student).order_by(Student.name)
        if course is not None:
            statement = statement.where(Student.course == course)
        result = await session.scalars(statement)
        return list(result)

    @application.get(
        "/students/{student_id}",
        response_model=StudentResponse,
        tags=["Students"],
    )
    async def get_student(
        student_id: int,
        current_user: CurrentUser,
        session: DatabaseSession,
    ) -> Student:
        student = await session.get(Student, student_id)
        if student is None:
            raise StudentNotFoundError(student_id)
        return student

    @application.post(
        "/students",
        response_model=StudentResponse,
        status_code=status.HTTP_201_CREATED,
        tags=["Students"],
    )
    async def create_student(
        student_data: StudentCreate,
        current_user: CurrentUser,
        session: DatabaseSession,
    ) -> Student:
        student = Student(
            created_by=current_user.username,
            **student_data.model_dump(),
        )
        session.add(student)
        try:
            await session.commit()
        except IntegrityError:
            await session.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A student with this email already exists",
            )
        await session.refresh(student)
        return student

    @application.delete(
        "/students/{student_id}",
        response_model=Message,
        tags=["Students"],
    )
    async def delete_student(
        student_id: int,
        admin_user: AdminUser,
        session: DatabaseSession,
    ) -> Message:
        student = await session.get(Student, student_id)
        if student is None:
            raise StudentNotFoundError(student_id)
        await session.delete(student)
        await session.commit()
        return Message(
            message=f"{admin_user.username} deleted student {student_id}"
        )

    return application


app = create_app()
