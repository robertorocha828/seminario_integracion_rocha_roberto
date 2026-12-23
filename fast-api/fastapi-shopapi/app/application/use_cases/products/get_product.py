# app/application/use_cases/products/get_product.py
from app.application.use_cases.products.common import to_view
from app.application.use_cases.products.dtos import ProductView
from app.domain.exceptions import NotFoundError
from app.domain.repositories.product_repository import ProductRepository


class GetProductUseCase:
    def __init__(self, products: ProductRepository) -> None:
        self.products = products

    def execute(self, product_id: int) -> ProductView:
        producto = self.products.get_by_id(product_id)
        if producto is None:
            raise NotFoundError("Not found.")
        return to_view(producto, self.products)