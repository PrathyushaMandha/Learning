from fastapi import Request, status
from fastapi.responses import JSONResponse


class StudentNotFoundError(Exception):
    def __init__(self, student_id: int) -> None:
        self.student_id = student_id


async def student_not_found_handler(
    request: Request,
    exc: StudentNotFoundError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={
            "error": "student_not_found",
            "message": f"Student {exc.student_id} was not found",
            "path": request.url.path,
        },
    )
