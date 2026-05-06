from typing import Any, Generic, Optional, TypeVar

from fastapi import status
from pydantic import BaseModel

T = TypeVar("T")


class SuccessResponse(BaseModel, Generic[T]):
    code: int = status.HTTP_200_OK
    message: str
    data: Optional[T] = None


class ErrorResponse(BaseModel):
    code: int = status.HTTP_400_BAD_REQUEST
    message: str
    details: Optional[Any] = None
