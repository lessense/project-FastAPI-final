from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from src.infrastructure.sqlite.database import get_db
from src.infrastructure.sqlite.models.category import Category
from src.domain.use_cases.category import CategoryUseCase
from src.domain.use_cases.posts import PostUseCase
from src.schemas.category import CategoryCreate, CategoryUpdate, CategoryOut
from src.schemas.posts import PostOut

router = APIRouter(prefix="/categories", tags=["Categories"])


def get_use_case(db: Session = Depends(get_db)) -> CategoryUseCase:
    return CategoryUseCase(db)


@router.get("/", response_model=List[CategoryOut])
async def get_all_categories(use_case: CategoryUseCase = Depends(get_use_case)):
    return use_case.get_all()


@router.post("/", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
async def create_category(category_data: CategoryCreate, use_case: CategoryUseCase = Depends(get_use_case)):
    return use_case.create_category(category_data)


@router.put("/{category_id}", response_model=CategoryOut)
async def update_category(category_id: int, category_data: CategoryUpdate,
                          use_case: CategoryUseCase = Depends(get_use_case)):
    return use_case.update_category(category_id, category_data)


@router.delete("/{category_id}")
async def delete_category(category_id: int, use_case: CategoryUseCase = Depends(get_use_case)):
    use_case.delete_category(category_id)
    return {"detail": f"Категория {category_id} успешно удалена"}


@router.get("/{slug}/", response_model=List[PostOut])
async def get_posts_by_category(slug: str, db: Session = Depends(get_db)):
    """Получить посты по слагу категории."""
    category = db.query(Category).filter(Category.slug == slug, Category.is_published == True).first()
    if not category:
        raise HTTPException(status_code=404, detail="Категория не найдена")

    use_case = PostUseCase(db)
    posts = use_case.get_published()
    filtered_posts = [post for post in posts if post.category_id == category.id]
    return filtered_posts
