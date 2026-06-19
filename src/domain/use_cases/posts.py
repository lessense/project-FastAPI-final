from typing import List, Optional
from sqlalchemy.orm import Session
from src.infrastructure.sqlite.repositories.post_repository import PostRepository
from src.core.exceptions import NotFoundError, DatabaseError
from src.schemas.posts import PostCreate, PostUpdate, PostOut


class PostUseCase:
    def __init__(self, db: Session):
        self.repo = PostRepository(db)

    def get_all(self) -> List[PostOut]:
        """Получить все посты (без фильтрации)."""
        try:
            posts = self.repo.get_all()
            return [PostOut.model_validate(post) for post in posts]
        except DatabaseError as e:
            raise e

    def get_published(self) -> List[PostOut]:
        """Получить опубликованные посты с фильтрацией."""
        try:
            posts = self.repo.get_published()
            return [PostOut.model_validate(post) for post in posts]
        except DatabaseError as e:
            raise e

    def get_by_id(self, post_id: int, published_only: bool = True) -> Optional[PostOut]:
        """Получить пост по ID (опционально — только опубликованный)."""
        try:
            if published_only:
                post = self.repo.get_published_by_id(post_id)
            else:
                post = self.repo.get_by_id(post_id)
            if not post:
                raise NotFoundError("Пост", id=post_id)
            return PostOut.model_validate(post)
        except DatabaseError as e:
            raise e

    def create_post(self, data: PostCreate) -> PostOut:
        try:
            post = self.repo.create(data.model_dump())
            return PostOut.model_validate(post)
        except DatabaseError as e:
            raise e

    def update_post(self, post_id: int, data: PostUpdate) -> PostOut:
        try:
            update_data = {k: v for k, v in data.model_dump().items() if v is not None}
            if not update_data:
                raise ValueError("Нет данных для обновления")
            post = self.repo.update(post_id, update_data)
            if not post:
                raise NotFoundError("Пост", id=post_id)
            return PostOut.model_validate(post)
        except DatabaseError as e:
            raise e

    def delete_post(self, post_id: int) -> None:
        try:
            if not self.repo.delete(post_id):
                raise NotFoundError("Пост", id=post_id)
        except DatabaseError as e:
            raise e

def get_popular(self) -> List[PostOut]:
    posts = self.repo.get_popular()
    return [PostOut.model_validate(post) for post in posts]
