from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class UserProfile(BaseModel):
    id: int
    username: str
    email: Optional[str] = None
    avatar: Optional[str] = None
    bio: Optional[str] = None
    created_at: datetime


class UserProfileUpdate(BaseModel):
    email: Optional[str] = None
    bio: Optional[str] = Field(None, max_length=500)
