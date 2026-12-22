# app/application/use_cases/categories/list_category_products.py
from app.domain.entities.product import Product
from app.domain.exceptions import NotFoundError
from app.domain.repositories.category_repository import CategoryRepository
from app.domain.repositories.product_repository import ProductRepository
from app.domain.value_objects import Page


class ListCategoryProductsUseCase:
    def __init__(self, categories: CategoryRepository, products: ProductRepository) -> None:
        self.categories = categories
        self.products = products

    def execute(self, category_id: int, page: int, page_size: int) -> Page[Product]:
        if self.categories.get_by_id(category_id) is None:
            raise NotFoundError("Not found.")
        return self.products.list_active_by_category(category_id, page, page_size)