from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestException, ConflictException, NotFoundException, UnauthorizedException
from app.core.security import hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate
from app.services.base_service import BaseService


class UserService(BaseService[User, UserRepository]):
    def __init__(self, db: Session) -> None:
        super().__init__(UserRepository(db))

    def get_by_id_or_404(self, user_id: int) -> User:
        user = self.repository.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")
        return user

    def create_user(self, data: UserCreate) -> User:
        if self.repository.get_by_email(data.email):
            raise ConflictException("Email already registered")
        return self.repository.create_from_dict({
            "email": data.email,
            "full_name": data.full_name,
            "hashed_password": hash_password(data.password),
        })

    def update_user(self, user_id: int, data: UserUpdate) -> User:
        self.get_by_id_or_404(user_id)
        update_data = {}
        if data.email is not None:
            update_data["email"] = data.email
        if data.full_name is not None:
            update_data["full_name"] = data.full_name
        if data.password is not None:
            update_data["hashed_password"] = hash_password(data.password)
        return self.repository.update(user_id, update_data)

    def delete_user(self, user_id: int) -> None:
        self.get_by_id_or_404(user_id)
        self.repository.delete(user_id)

    def authenticate(self, email: str, password: str) -> User:
        user = self.repository.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedException("Incorrect email or password")
        if not user.is_active:
            raise BadRequestException("Inactive user")
        return user
