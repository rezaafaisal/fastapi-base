from fastapi import APIRouter
from jose import JWTError, ExpiredSignatureError

from app.core.exceptions import UnauthorizedException
from app.core.security import decode_token
from app.schemas.auth import CheckTokenRequest
from app.schemas.response import SuccessResponse

router = APIRouter()


@router.post("/check-token", response_model=SuccessResponse[dict])
def check_token(payload: CheckTokenRequest):
    try:
        claims = decode_token(payload.token)
    except ExpiredSignatureError:
        raise UnauthorizedException("Token has expired")
    except JWTError:
        raise UnauthorizedException("Invalid token")

    if claims.get("type") not in ("access", "refresh"):
        raise UnauthorizedException("Invalid token type")

    return SuccessResponse(
        message="Token is valid",
        data={
            "sub": claims.get("sub"),
            "type": claims.get("type"),
        },
    )
