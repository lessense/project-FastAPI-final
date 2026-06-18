from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class CategoryBase(BaseModel):
    title: str = Field(..., max_length=256)
    slug: str = Field(..., max_length=64)
    description: Optional[str] = Field(None, max_length=512)
    is_published: bool = True


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=256)
    slug: Optional[str] = Field(None, max_length=64)
    description: Optional[str] = Field(None, max_length=512)
    is_published: Optional[bool] = None


class CategoryOut(CategoryBase):
    id: int
    created_at: datetime
