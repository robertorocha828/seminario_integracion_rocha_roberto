# app/application/use_cases/categories/list_categories.py
from app.application.use_cases.categories.dtos import CategoryView
from app.domain.repositories.category_repository import CategoryFilters, CategoryRepository
from app.domain.repositories.product_repository import ProductRepository
from app.domain.value_objects import Page


class ListCategoriesUseCase:
    def __init__(self, categories: CategoryRepository, products: ProductRepository) -> None:
        self.categories = categories
        self.products = products

    def execute(self, filters: CategoryFilters, page: int, page_size: int) -> Page[CategoryView]:
        pagina = self.categories.list(filters, page, page_size)
        vistas = [
            CategoryView(c, self.products.count_active_by_category(c.id)) for c in pagina.items
        ]
        return Page(items=vistas, total=pagina.total, page=page, page_size=page_size)