import logging
from typing import Any, Optional

from fastapi import Request, status
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class CustomException(Exception):
    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        details: Optional[Any] = None,
    ):
        self.message = message
        self.status_code = status_code
        self.details = details
        super().__init__(self.message)


class BadRequestException(CustomException):
    def __init__(self, message: str = "Bad request", details: Any = None):
        super().__init__(message, status.HTTP_400_BAD_REQUEST, details)


class UnauthorizedException(CustomException):
    def __init__(self, message: str = "Unauthorized", details: Any = None):
        super().__init__(message, status.HTTP_401_UNAUTHORIZED, details)


class ForbiddenException(CustomException):
    def __init__(self, message: str = "Forbidden", details: Any = None):
        super().__init__(message, status.HTTP_403_FORBIDDEN, details)


class NotFoundException(CustomException):
    def __init__(self, message: str = "Resource not found", details: Any = None):
        super().__init__(message, status.HTTP_404_NOT_FOUND, details)


class ConflictException(CustomException):
    def __init__(self, message: str = "Conflict", details: Any = None):
        super().__init__(message, status.HTTP_409_CONFLICT, details)


class UnprocessableException(CustomException):
    def __init__(self, message: str = "Unprocessable entity", details: Any = None):
        super().__init__(message, status.HTTP_422_UNPROCESSABLE_ENTITY, details)


class InternalServerException(CustomException):
    def __init__(self, message: str = "Internal server error", details: Any = None):
        super().__init__(message, status.HTTP_500_INTERNAL_SERVER_ERROR, details)


async def custom_exception_handler(request: Request, exc: CustomException):
    if exc.status_code >= 500:
        logger.exception(f"{exc.status_code} | {exc.message} | path={request.url.path}")
    else:
        logger.warning(f"{exc.status_code} | {exc.message} | path={request.url.path}")

    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.status_code, "message": exc.message, "details": exc.details},
    )


async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception(f"UnhandledException | path={request.url.path}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"code": 500, "message": "Unexpected server error", "details": None},
    )
