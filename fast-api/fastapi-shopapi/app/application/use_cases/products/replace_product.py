# app/application/use_cases/products/replace_product.py
from decimal import Decimal

from app.application.use_cases.products.common import (
    obtener_categoria_activa,
    to_view,
    validar_precio_stock,
)
from app.application.use_cases.products.dtos import ProductView
from app.domain.exceptions import NotFoundError
from app.domain.repositories.category_repository import CategoryRepository
from app.domain.repositories.product_repository import ProductRepository


class ReplaceProductUseCase:
    def __init__(self, products: ProductRepository, categories: CategoryRepository) -> None:
        self.products = products
        self.categories = categories

    def execute(
        self,
        product_id: int,
        name: str,
        description: str,
        price: Decimal,
        stock: int,
        is_active: bool,
        category_id: int,
    ) -> ProductView:
        producto = self.products.get_by_id(product_id)
        if producto is None:
            raise NotFoundError("Not found.")

        validar_precio_stock(price, stock)
        categoria = obtener_categoria_activa(self.categories, category_id)

        producto.name = name
        producto.description = description
        producto.price = price
        producto.stock = stock
        producto.is_active = is_active
        producto.category_id = categoria.id

        actualizado = self.products.update(producto)
        return to_view(actualizado, self.products)