from pydantic import BaseModel, Field
from typing import Optional


class Token(BaseModel):
    """Схема для JWT токена."""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Данные внутри токена."""
    username: str


class LoginRequest(BaseModel):
    """Запрос на логин."""
    username: str = Field(..., min_length=3, max_length=150)
    password: str = Field(..., min_length=1)


class RegisterRequest(BaseModel):
    """Запрос на регистрацию."""
    username: str = Field(..., min_length=3, max_length=150)
    password: str = Field(..., min_length=6)
    email: str = Field(default="", max_length=254)


# ========== Добавленные схемы для регистрации ==========

class UserCreate(BaseModel):
    """Схема для создания пользователя."""
    username: str = Field(..., min_length=3, max_length=150)
    password: str = Field(..., min_length=6)
    email: Optional[str] = Field(default=None, max_length=254)


class UserRead(BaseModel):
    """Схема для чтения данных пользователя."""
    id: int
    username: str
    email: Optional[str] = None
