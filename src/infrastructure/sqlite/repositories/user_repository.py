from typing import List, Optional
from sqlalchemy.orm import Session
from src.infrastructure.sqlite.models.users import User
from src.core.exceptions import DatabaseError


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[User]:
        try:
            return self.db.query(User).all()
        except Exception as e:
            raise DatabaseError(f"Ошибка получения пользователей: {str(e)}")

    def get_by_id(self, user_id: int) -> Optional[User]:
        try:
            return self.db.query(User).filter(User.id == user_id).first()
        except Exception as e:
            raise DatabaseError(f"Ошибка получения пользователя: {str(e)}")

    def get_by_username(self, username: str) -> Optional[User]:
        try:
            return self.db.query(User).filter(User.username == username).first()
        except Exception as e:
            raise DatabaseError(f"Ошибка получения пользователя: {str(e)}")

    def create(self, data: dict) -> User:
        try:
            user = User(**data)
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
            return user
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Ошибка создания пользователя: {str(e)}")

    def update(self, user_id: int, data: dict) -> Optional[User]:
        try:
            user = self.get_by_id(user_id)
            if not user:
                return None
            for key, value in data.items():
                if value is not None:
                    setattr(user, key, value)
            self.db.commit()
            self.db.refresh(user)
            return user
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Ошибка обновления пользователя: {str(e)}")

    def delete(self, user_id: int) -> bool:
        try:
            user = self.get_by_id(user_id)
            if not user:
                return False
            self.db.delete(user)
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Ошибка удаления пользователя: {str(e)}")
