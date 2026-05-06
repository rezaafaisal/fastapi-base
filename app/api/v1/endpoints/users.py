from fastapi import APIRouter, Query, status

from app.dependencies.auth import CurrentUserDep, RequireSuperuserDep
from app.dependencies.services import UserServiceDep
from app.schemas.response import SuccessResponse
from app.schemas.user import UserCreate, UserResponse, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=SuccessResponse[UserResponse])
def get_me(current_user: CurrentUserDep):
    return SuccessResponse(message="Success", data=current_user)


@router.get("/", response_model=SuccessResponse[list[UserResponse]])
def list_users(
    _: RequireSuperuserDep,
    user_service: UserServiceDep,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1),
):
    return SuccessResponse(message="Success", data=user_service.get_all(skip=skip, limit=limit))


@router.get("/{user_id}", response_model=SuccessResponse[UserResponse])
def get_user(user_id: int, _: CurrentUserDep, user_service: UserServiceDep):
    return SuccessResponse(message="Success", data=user_service.get_by_id_or_404(user_id))


@router.post("/", response_model=SuccessResponse[UserResponse], status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate, user_service: UserServiceDep):
    return SuccessResponse(message="User created", data=user_service.create_user(data))


@router.patch("/{user_id}", response_model=SuccessResponse[UserResponse])
def update_user(user_id: int, data: UserUpdate, _: CurrentUserDep, user_service: UserServiceDep):
    return SuccessResponse(message="User updated", data=user_service.update_user(user_id, data))


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, _: RequireSuperuserDep, user_service: UserServiceDep):
    user_service.delete_user(user_id)
