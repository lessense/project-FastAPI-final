from typing import List, Optional
from sqlalchemy.orm import Session
from src.infrastructure.sqlite.repositories.user_repository import UserRepository
from src.core.exceptions import NotFoundError, DatabaseError
from src.schemas.users import UserCreate, UserUpdate, UserOut
from src.core.security import get_password_hash


class UserUseCase:
    def __init__(self, db: Session = None):
        self.repo = UserRepository(db)

    def get_all(self) -> List[UserOut]:
        try:
            users = self.repo.get_all()
            return [UserOut.model_validate(user) for user in users]
        except DatabaseError as e:
            raise e

    def get_by_id(self, user_id: int) -> Optional[UserOut]:
        try:
            user = self.repo.get_by_id(user_id)
            if not user:
                raise NotFoundError("Пользователь", id=user_id)
            return UserOut.model_validate(user)
        except DatabaseError as e:
            raise e

    def create_user(self, data: UserCreate) -> UserOut:
        try:
            # Хешируем пароль
            user_data = data.model_dump()
            user_data["password"] = get_password_hash(user_data["password"])
            user = self.repo.create(user_data)
            return UserOut.model_validate(user)
        except DatabaseError as e:
            raise e

    def update_user(self, user_id: int, data: UserUpdate) -> UserOut:
        try:
            update_data = data.model_dump(exclude_none=True)
            # Если пароль передан — хешируем
            if "password" in update_data and update_data["password"]:
                update_data["password"] = get_password_hash(update_data["password"])
            user = self.repo.update(user_id, update_data)
            if not user:
                raise NotFoundError("Пользователь", id=user_id)
            return UserOut.model_validate(user)
        except DatabaseError as e:
            raise e

    def delete_user(self, user_id: int) -> None:
        try:
            if not self.repo.delete(user_id):
                raise NotFoundError("Пользователь", id=user_id)
        except DatabaseError as e:
            raise e
