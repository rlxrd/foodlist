from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


# Tag schemas
class TagBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)


class TagCreate(TagBase):
    pass


class Tag(TagBase):
    id: int

    class Config:
        from_attributes = True


# Dish schemas
class DishBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    calories: Optional[float] = Field(None, ge=0)


class DishCreate(DishBase):
    tag_ids: List[int] = []


class DishUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    calories: Optional[float] = Field(None, ge=0)
    tag_ids: Optional[List[int]] = None


class Dish(DishBase):
    id: int
    image_path: Optional[str] = None
    created_at: datetime
    tags: List[Tag] = []

    class Config:
        from_attributes = True


class DishListResponse(BaseModel):
    items: List[Dish]
    total: int
    page: int
    pages: int


# User schemas
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class User(UserBase):
    id: int
    is_admin: bool

    class Config:
        from_attributes = True


# Auth schemas
class Token(BaseModel):
    access_token: str
    token_type: str
    user: User


class LoginRequest(BaseModel):
    username: str
    password: str
