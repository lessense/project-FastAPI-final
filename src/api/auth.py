# src/api/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from src.infrastructure.sqlite.database import get_db
from src.infrastructure.sqlite.models.users import User
from src.schemas.auth import LoginRequest, RegisterRequest, Token
from src.core.security import (
    authenticate_user,
    create_access_token,
    get_password_hash,
    verify_password
)
from src.core.exceptions import AlreadyExistsError

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(user_data: RegisterRequest, db: Session = Depends(get_db)):
    """Регистрация нового пользователя."""
    # Проверка, существует ли пользователь
    existing_user = db.query(User).filter(User.username == user_data.username).first()
    if existing_user:
        raise AlreadyExistsError("Пользователь", "username", user_data.username)

    # Создание нового пользователя
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        username=user_data.username,
        password=hashed_password,
        email=user_data.email,
        is_active=True
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Создание токена
    access_token = create_access_token(data={"sub": new_user.username})
    return Token(access_token=access_token)


@router.post("/login", response_model=Token)
async def login(user_data: LoginRequest, db: Session = Depends(get_db)):
    """Аутентификация пользователя и получение токена."""
    user = authenticate_user(db, user_data.username, user_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверное имя пользователя или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": user.username})
    return Token(access_token=access_token)