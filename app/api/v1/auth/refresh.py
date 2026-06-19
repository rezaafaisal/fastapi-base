from fastapi import APIRouter
from jose import JWTError, ExpiredSignatureError

from app.core.exceptions import UnauthorizedException
from app.core.security import decode_token, create_access_token, create_refresh_token
from app.dependencies.services import UserServiceDep
from app.schemas.auth import TokenRefresh, TokenWithUser
from app.schemas.response import SuccessResponse
from app.schemas.user import UserResponse

router = APIRouter()


@router.post("/refresh", response_model=SuccessResponse[TokenWithUser])
def refresh_token(payload: TokenRefresh, user_service: UserServiceDep):
    try:
        claims = decode_token(payload.refresh_token)
    except ExpiredSignatureError:
        raise UnauthorizedException("Refresh token has expired")
    except JWTError:
        raise UnauthorizedException("Invalid refresh token")

    if claims.get("type") != "refresh":
        raise UnauthorizedException("Invalid token type")

    user_id = claims.get("sub")
    if not user_id:
        raise UnauthorizedException("Invalid token payload")

    user = user_service.get_by_id_or_404(int(user_id))

    return SuccessResponse(
        message="Token refreshed successfully",
        data=TokenWithUser(
            access_token=create_access_token(user.id),
            refresh_token=create_refresh_token(user.id),
            user=UserResponse.model_validate(user),
        ),
    )
