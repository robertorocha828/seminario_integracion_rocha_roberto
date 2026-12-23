# app/application/use_cases/products/delete_product.py
from app.domain.exceptions import NotFoundError
from app.domain.repositories.product_repository import ProductRepository


class DeleteProductUseCase:
    def __init__(self, products: ProductRepository) -> None:
        self.products = products

    def execute(self, product_id: int) -> None:
        producto = self.products.get_by_id(product_id)
        if producto is None:
            raise NotFoundError("Not found.")
        self.products.delete(producto)