from typing import Any, Optional

from fastapi import status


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
