# app/application/use_cases/products/create_product.py
from decimal import Decimal

from app.application.use_cases.products.common import (
    obtener_categoria_activa,
    to_view,
    validar_precio_stock,
)
from app.application.use_cases.products.dtos import ProductView
from app.domain.entities.product import Product
from app.domain.repositories.category_repository import CategoryRepository
from app.domain.repositories.product_repository import ProductRepository


class CreateProductUseCase:
    def __init__(self, products: ProductRepository, categories: CategoryRepository) -> None:
        self.products = products
        self.categories = categories

    def execute(
        self,
        name: str,
        description: str,
        price: Decimal,
        stock: int,
        is_active: bool,
        category_id: int,
    ) -> ProductView:
        validar_precio_stock(price, stock)
        categoria = obtener_categoria_activa(self.categories, category_id)

        creado = self.products.add(
            Product(
                id=None,
                name=name,
                description=description,
                price=price,
                stock=stock,
                is_active=is_active,
                category_id=categoria.id,
            )
        )
        return to_view(creado, self.products)