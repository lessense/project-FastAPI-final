from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_
from src.infrastructure.sqlite.models.posts import Post
from src.core.exceptions import DatabaseError, NotFoundError


class PostRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[Post]:
        """Получить все посты."""
        try:
            return self.db.query(Post).all()
        except Exception as e:
            raise DatabaseError(f"Ошибка получения постов: {str(e)}")

    def get_published(self) -> List[Post]:
        """Получить только опубликованные посты с фильтрацией."""
        try:
            now = datetime.now()
            return self.db.query(Post).filter(
                and_(
                    Post.is_published == True,
                    Post.pub_date <= now,
                    Post.category.has(is_published=True)
                )
            ).all()
        except Exception as e:
            raise DatabaseError(f"Ошибка получения опубликованных постов: {str(e)}")

    def get_by_id(self, post_id: int) -> Optional[Post]:
        try:
            return self.db.query(Post).filter(Post.id == post_id).first()
        except Exception as e:
            raise DatabaseError(f"Ошибка получения поста ID {post_id}: {str(e)}")

    def get_published_by_id(self, post_id: int) -> Optional[Post]:
        """Получить опубликованный пост по ID."""
        try:
            now = datetime.now()
            return self.db.query(Post).filter(
                and_(
                    Post.id == post_id,
                    Post.is_published == True,
                    Post.pub_date <= now,
                    Post.category.has(is_published=True)
                )
            ).first()
        except Exception as e:
            raise DatabaseError(f"Ошибка получения опубликованного поста: {str(e)}")

    def create(self, data: dict) -> Post:
        try:
            post = Post(**data)
            self.db.add(post)
            self.db.commit()
            self.db.refresh(post)
            return post
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Ошибка создания поста: {str(e)}")

    def update(self, post_id: int, data: dict) -> Optional[Post]:
        try:
            post = self.get_by_id(post_id)
            if not post:
                return None
            for key, value in data.items():
                if value is not None:
                    setattr(post, key, value)
            self.db.commit()
            self.db.refresh(post)
            return post
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Ошибка обновления поста: {str(e)}")

    def delete(self, post_id: int) -> bool:
        try:
            post = self.get_by_id(post_id)
            if not post:
                return False
            self.db.delete(post)
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Ошибка удаления поста: {str(e)}")

    def get_popular(self, limit: int = 10) -> List[Post]:
        return self.db.query(Post).order_by(Post.views.desc()).limit(limit).all()
