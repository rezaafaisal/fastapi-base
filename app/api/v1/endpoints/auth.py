from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from jose import JWTError

from app.core.exceptions import UnauthorizedException
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.dependencies.db import DatabaseDep
from app.dependencies.services import UserServiceDep
from app.repositories.user_repository import UserRepository
from app.schemas.auth import Token, TokenRefresh
from app.schemas.response import SuccessResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=SuccessResponse[Token])
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    user_service: UserServiceDep,
):
    user = user_service.authenticate(form_data.username, form_data.password)
    token = Token(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )
    return SuccessResponse(message="Login successful", data=token)


@router.post("/refresh", response_model=SuccessResponse[Token])
def refresh_token(body: TokenRefresh, db: DatabaseDep):
    try:
        payload = decode_token(body.refresh_token)
        if payload.get("type") != "refresh":
            raise UnauthorizedException("Invalid refresh token")
        user_id = payload.get("sub")
    except JWTError:
        raise UnauthorizedException("Invalid refresh token")

    user = UserRepository(db).get_by_id(int(user_id))
    if not user:
        raise UnauthorizedException("Invalid refresh token")

    token = Token(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )
    return SuccessResponse(message="Token refreshed", data=token)
