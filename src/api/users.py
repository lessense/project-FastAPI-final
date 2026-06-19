from fastapi import APIRouter, status, Depends, HTTPException, File, UploadFile
from typing import List
from sqlalchemy.orm import Session
from datetime import datetime
import shutil
import os

from src.infrastructure.sqlite.database import get_db
from src.schemas.users import UserCreate, UserOut, UserUpdate, UserProfile
from src.domain.use_cases.users import UserUseCase
from src.core.security import get_current_user
from src.infrastructure.sqlite.models.users import User

router = APIRouter(prefix="/users", tags=["Users"])
AVATAR_DIR = "static/avatars"
os.makedirs(AVATAR_DIR, exist_ok=True)



def get_use_case(db: Session = Depends(get_db)) -> UserUseCase:
    return UserUseCase(db)


# Административные функции (только для суперпользователей)
@router.get("/", response_model=List[UserOut])
async def get_all_users(
        current_user: User = Depends(get_current_user),
        use_case: UserUseCase = Depends(get_use_case)
):
    """Получить всех пользователей (только для админов)."""
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    return use_case.get_all()


@router.post("/", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def create_user(
        user_data: UserCreate,
        current_user: User = Depends(get_current_user),
        use_case: UserUseCase = Depends(get_use_case)
):
    """Создать пользователя (только для админов)."""
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    return use_case.create_user(user_data)


@router.put("/{user_id}", response_model=UserOut)
async def update_user(
        user_id: int,
        user_data: UserUpdate,
        current_user: User = Depends(get_current_user),
        use_case: UserUseCase = Depends(get_use_case)
):
    """Обновить пользователя (только для админов)."""
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    return use_case.update_user(user_id, user_data)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
        user_id: int,
        current_user: User = Depends(get_current_user),
        use_case: UserUseCase = Depends(get_use_case)
):
    """Удалить пользователя (только для админов)."""
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    use_case.delete_user(user_id)
    return None


# Эндпоинты для профиля (для авторизованных пользователей)

@router.get("/profile", response_model=UserProfile)
async def get_profile(
        current_user: User = Depends(get_current_user)
):
    """Получить профиль текущего пользователя."""
    from src.schemas.users import UserProfile
    return UserProfile(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        avatar=current_user.avatar,
        bio=current_user.bio,
        created_at=current_user.created_at
    )


@router.put("/profile", response_model=UserProfile)
async def update_profile(
        profile_data: UserUpdate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """Обновить свой профиль."""
    from src.schemas.users import UserProfile

    if profile_data.email is not None:
        current_user.email = profile_data.email
    if profile_data.bio is not None:
        current_user.bio = profile_data.bio
    db.commit()
    db.refresh(current_user)

    return UserProfile(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        avatar=current_user.avatar,
        bio=current_user.bio,
        created_at=current_user.created_at
    )


@router.post("/profile/avatar", response_model=UserProfile)
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Файл должен быть изображением")

    # Получаем пользователя в текущей сессии
    user = db.query(User).filter(User.id == current_user.id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    ext = file.filename.split(".")[-1]
    filename = f"{user.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.{ext}"
    file_path = os.path.join(AVATAR_DIR, filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    user.avatar = f"/static/avatars/{filename}"
    db.commit()
    db.refresh(user)

    return UserProfile(
        id=user.id,
        username=user.username,
        email=user.email,
        avatar=user.avatar,
        bio=user.bio,
        created_at=user.created_at
    )
