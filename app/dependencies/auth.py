from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.core.security import decode_token
from app.db.session import get_db
from app.models.user import User
from app.repositories.user_repository import UserRepository

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    try:
        payload = decode_token(credentials.credentials)
        user_id = payload.get("sub")
        if not user_id or payload.get("type") != "access":
            raise UnauthorizedException()
    except JWTError:
        raise UnauthorizedException()

    user = UserRepository(db).get_by_id(int(user_id))
    if not user:
        raise UnauthorizedException()
    return user


def require_superuser(user: User = Depends(get_current_user)) -> User:
    if not user.is_superuser:
        raise ForbiddenException("Superuser only")
    return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]
RequireSuperuserDep = Annotated[User, Depends(require_superuser)]
