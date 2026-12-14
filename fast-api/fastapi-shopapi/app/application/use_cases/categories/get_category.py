# app/application/use_cases/categories/get_category.py
from app.application.use_cases.categories.dtos import CategoryView
from app.domain.exceptions import NotFoundError
from app.domain.repositories.category_repository import CategoryRepository
from app.domain.repositories.product_repository import ProductRepository


class GetCategoryUseCase:
    def __init__(self, categories: CategoryRepository, products: ProductRepository) -> None:
        self.categories = categories
        self.products = products

    def execute(self, category_id: int) -> CategoryView:
        categoria = self.categories.get_by_id(category_id)
        if categoria is None:
            raise NotFoundError("Not found.")
        return CategoryView(categoria, self.products.count_active_by_category(category_id))