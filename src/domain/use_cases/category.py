from typing import List, Optional
from sqlalchemy.orm import Session
from src.infrastructure.sqlite.repositories.category_repository import CategoryRepository
from src.core.exceptions import NotFoundError, DatabaseError
from src.schemas.category import CategoryCreate, CategoryUpdate, CategoryOut


class CategoryUseCase:
    def __init__(self, db: Session):
        self.repo = CategoryRepository(db)

    def get_all(self) -> List[CategoryOut]:
        try:
            categories = self.repo.get_all()
            return [CategoryOut.model_validate(cat) for cat in categories]
        except DatabaseError as e:
            raise e

    def get_by_id(self, category_id: int) -> Optional[CategoryOut]:
        try:
            category = self.repo.get_by_id(category_id)
            if not category:
                raise NotFoundError("Категория", id=category_id)
            return CategoryOut.model_validate(category)
        except DatabaseError as e:
            raise e

    def create_category(self, data: CategoryCreate) -> CategoryOut:
        try:
            category = self.repo.create(data.model_dump())
            return CategoryOut.model_validate(category)
        except DatabaseError as e:
            raise e

    def update_category(self, category_id: int, data: CategoryUpdate) -> CategoryOut:
        try:
            update_data = {k: v for k, v in data.model_dump().items() if v is not None}
            if not update_data:
                raise ValueError("Нет данных для обновления")
            category = self.repo.update(category_id, update_data)
            if not category:
                raise NotFoundError("Категория", id=category_id)
            return CategoryOut.model_validate(category)
        except DatabaseError as e:
            raise e

    def delete_category(self, category_id: int) -> None:
        try:
            if not self.repo.delete(category_id):
                raise NotFoundError("Категория", id=category_id)
        except DatabaseError as e:
            raise e