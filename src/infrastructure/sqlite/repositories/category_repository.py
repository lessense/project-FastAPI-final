from typing import List, Optional
from sqlalchemy.orm import Session
from src.infrastructure.sqlite.models.category import Category
from src.core.exceptions import DatabaseError


class CategoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[Category]:
        try:
            return self.db.query(Category).all()
        except Exception as e:
            raise DatabaseError(f"Ошибка получения категорий: {str(e)}")

    def get_by_id(self, category_id: int) -> Optional[Category]:
        try:
            return self.db.query(Category).filter(Category.id == category_id).first()
        except Exception as e:
            raise DatabaseError(f"Ошибка получения категории: {str(e)}")

    def get_by_slug(self, slug: str) -> Optional[Category]:
        try:
            return self.db.query(Category).filter(Category.slug == slug).first()
        except Exception as e:
            raise DatabaseError(f"Ошибка получения категории по slug: {str(e)}")

    def create(self, data: dict) -> Category:
        try:
            category = Category(**data)
            self.db.add(category)
            self.db.commit()
            self.db.refresh(category)
            return category
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Ошибка создания категории: {str(e)}")

    def update(self, category_id: int, data: dict) -> Optional[Category]:
        try:
            category = self.get_by_id(category_id)
            if not category:
                return None
            for key, value in data.items():
                if value is not None:
                    setattr(category, key, value)
            self.db.commit()
            self.db.refresh(category)
            return category
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Ошибка обновления категории: {str(e)}")

    def delete(self, category_id: int) -> bool:
        try:
            category = self.get_by_id(category_id)
            if not category:
                return False
            self.db.delete(category)
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Ошибка удаления категории: {str(e)}")
