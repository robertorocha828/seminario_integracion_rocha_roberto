# app/presentation/api/schemas/categories.py
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    description: str
    is_active: bool
    total_products: int
    created_at: datetime


class CategoryCreate(BaseModel):
    name: str
    slug: str | None = None
    description: str = ""
    is_active: bool = True


class CategoryUpdate(BaseModel):
    name: str | None = None
    slug: str | None = None
    description: str | None = None
    is_active: bool | None = None


class CategoryPut(BaseModel):
    name: str
    slug: str
    description: str
    is_active: bool


class CategoryStatsDetail(BaseModel):
    id: int
    name: str
    num_products: int
    is_active: bool


class CategoryStatsOut(BaseModel):
    total: int
    active: int
    inactive: int
    detail: list[CategoryStatsDetail]