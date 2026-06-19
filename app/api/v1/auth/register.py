from fastapi import APIRouter

from app.core.security import create_access_token, create_refresh_token
from app.dependencies.services import UserServiceDep
from app.schemas.auth import RegisterRequest, TokenWithUser
from app.schemas.response import SuccessResponse
from app.schemas.user import UserCreate, UserResponse

router = APIRouter()


@router.post("/register", response_model=SuccessResponse[TokenWithUser], status_code=201)
def register_user(payload: RegisterRequest, user_service: UserServiceDep):
    user = user_service.create_user(UserCreate(**payload.model_dump()))
    return SuccessResponse(
        code=201,
        message="Registration successful",
        data=TokenWithUser(
            access_token=create_access_token(user.id),
            refresh_token=create_refresh_token(user.id),
            user=UserResponse.model_validate(user),
        ),
    )
