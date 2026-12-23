# app/application/use_cases/products/restock_product.py
from typing import Any

from app.domain.exceptions import NotFoundError, SimpleError
from app.domain.repositories.product_repository import ProductRepository


class RestockProductUseCase:
    def __init__(self, products: ProductRepository) -> None:
        self.products = products

    def execute(self, product_id: int, quantity_raw: Any) -> tuple[int, str, int]:
        producto = self.products.get_by_id(product_id)
        if producto is None:
            raise NotFoundError("Not Found")

        try:
            quantity = int(quantity_raw)
            if quantity <= 0:
                raise ValueError
        except (ValueError, TypeError) as exc:
            raise SimpleError("Quantity must be a positive integer.") from exc

        producto.stock += quantity
        actualizado = self.products.update(producto)
        return actualizado.id, actualizado.name, actualizado.stock