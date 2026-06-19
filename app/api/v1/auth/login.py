from fastapi import APIRouter

from app.core.security import create_access_token, create_refresh_token
from app.dependencies.services import UserServiceDep
from app.schemas.auth import LoginRequest, TokenWithUser
from app.schemas.response import SuccessResponse
from app.schemas.user import UserResponse

router = APIRouter()


@router.post("/login", response_model=SuccessResponse[TokenWithUser])
def login_user(payload: LoginRequest, user_service: UserServiceDep):
    user = user_service.authenticate(payload.email, payload.password)
    return SuccessResponse(
        message="Login successful",
        data=TokenWithUser(
            access_token=create_access_token(user.id),
            refresh_token=create_refresh_token(user.id),
            user=UserResponse.model_validate(user),
        ),
    )
