# app/presentation/api/schemas/products.py
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class ProductSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    price: Decimal
    stock: int
    is_active: bool
    image_url: str | None = None