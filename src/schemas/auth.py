# src/schemas/auth.py
from pydantic import BaseModel, Field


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