# src/api/posts.py
from fastapi import APIRouter, status, HTTPException, Depends
from typing import List
from sqlalchemy.orm import Session

from src.schemas.posts import PostCreate, PostUpdate, PostOut
from src.domain.use_cases.posts import PostUseCase
from src.core.exceptions import AppException, NotFoundError, AlreadyExistsError, DatabaseError, ValidationError
from src.core.security import get_current_user
from src.infrastructure.sqlite.models.users import User
from src.infrastructure.sqlite.database import get_db
from src.infrastructure.sqlite.models.posts import Post

router = APIRouter(prefix="/posts", tags=["Posts"])


def get_use_case(db: Session = Depends(get_db)) -> PostUseCase:
    """Factory для получения UseCase с сессией."""
    return PostUseCase(db)


@router.get("/", response_model=List[PostOut])
async def get_all_posts(use_case: PostUseCase = Depends(get_use_case)):
    """Получить все посты."""
    return use_case.get_all()  # ← временно используем get_all() вместо get_published()


@router.get("/{post_id}", response_model=PostOut)
async def get_one_post(post_id: int, db: Session = Depends(get_db)):
    """Получить пост по ID (увеличивает счётчик просмотров)."""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")

    # Увеличиваем счётчик просмотров
    post.views += 1
    db.commit()
    db.refresh(post)

    return post


@router.post("/", response_model=PostOut, status_code=status.HTTP_201_CREATED)
async def create_post(
    post_data: PostCreate,
    current_user: User = Depends(get_current_user),
    use_case: PostUseCase = Depends(get_use_case)
):
    """Создать новый пост (только для авторизованных)."""
    try:
        # Подставляем author_id из текущего пользователя
        post_data.author_id = current_user.id
        return use_case.create_post(post_data)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.message)
    except AlreadyExistsError as e:
        raise HTTPException(status_code=409, detail=e.message)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.message)
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=e.message)
    except AppException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.put("/{post_id}", response_model=PostOut)
async def update_post(
    post_id: int,
    post_data: PostUpdate,
    current_user: User = Depends(get_current_user),
    use_case: PostUseCase = Depends(get_use_case)
):
    """Обновить пост (только для авторизованных)."""
    try:
        return use_case.update_post(post_id, post_data)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.message)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.message)
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=e.message)
    except AppException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    use_case: PostUseCase = Depends(get_use_case)
):
    """Удалить пост (только для авторизованных)."""
    try:
        use_case.delete_post(post_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.message)
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=e.message)
    except AppException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

@router.get("/popular/", response_model=List[PostOut])
async def get_popular_posts(db: Session = Depends(get_db)):
    """Получить самые популярные посты (по просмотрам)."""
    posts = db.query(Post).order_by(Post.views.desc()).limit(10).all()
    return posts
