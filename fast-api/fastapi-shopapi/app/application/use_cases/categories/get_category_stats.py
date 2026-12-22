# app/application/use_cases/categories/get_category_stats.py
from app.domain.repositories.category_repository import CategoryRepository
from app.domain.repositories.product_repository import ProductRepository
from app.domain.value_objects import CategoryStats, CategoryStatsDetail


class GetCategoryStatsUseCase:
    def __init__(self, categories: CategoryRepository, products: ProductRepository) -> None:
        self.categories = categories
        self.products = products

    def execute(self) -> CategoryStats:
        categorias = sorted(self.categories.list_all(), key=lambda c: c.name)
        detalle = [
            CategoryStatsDetail(
                id=c.id,
                name=c.name,
                num_products=self.products.count_active_by_category(c.id),
                is_active=c.is_active,
            )
            for c in categorias
        ]
        return CategoryStats(
            total=len(categorias),
            active=sum(1 for c in categorias if c.is_active),
            inactive=sum(1 for c in categorias if not c.is_active),
            detail=detalle,
        )