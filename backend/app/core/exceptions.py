import uuid
from typing import Any
from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse


class AppException(HTTPException):
    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        details: Any = None,
    ) -> None:
        super().__init__(status_code=status_code, detail=message)
        self.code = code
        self.message = message
        self.details = details


def raise_error(
    status_code: int,
    code: str,
    message: str,
    details: Any = None,
) -> None:
    raise AppException(status_code=status_code, code=code, message=message, details=details)


def not_found(entity: str = "Record", code: str = "NOT_FOUND") -> None:
    raise AppException(status.HTTP_404_NOT_FOUND, code, f"{entity} not found")


def forbidden(message: str = "Insufficient permissions", code: str = "FORBIDDEN") -> None:
    raise AppException(status.HTTP_403_FORBIDDEN, code, message)


def conflict(code: str, message: str, details: Any = None) -> None:
    raise AppException(status.HTTP_409_CONFLICT, code, message, details)


def unprocessable(code: str, message: str, details: Any = None) -> None:
    raise AppException(status.HTTP_422_UNPROCESSABLE_ENTITY, code, message, details)


async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    request_id = getattr(request.state, "request_id", str(uuid.uuid4()))
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
                "request_id": request_id,
            }
        },
    )
