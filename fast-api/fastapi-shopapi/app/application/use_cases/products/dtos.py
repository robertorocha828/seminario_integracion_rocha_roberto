# app/application/use_cases/products/dtos.py
from dataclasses import dataclass

from app.domain.entities.product import Product


@dataclass
class ProductView:
    product: Product
    category_total_products: int