# app/presentation/api/schemas/orders.py
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.presentation.api.schemas.products import ProductSummaryOut


class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product: ProductSummaryOut
    quantity: int
    unit_price: Decimal
    subtotal: float


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    status: str
    total: Decimal
    num_items: int
    items: list[OrderItemOut]
    created_at: datetime
    updated_at: datetime


class AddItemIn(BaseModel):
    product_id: int
    quantity: int = Field(ge=1)


class UpdateStatusIn(BaseModel):
    status: str


class OrderStatsOut(BaseModel):
    total_orders: int
    total_revenue: float
    by_status: dict[str, int]