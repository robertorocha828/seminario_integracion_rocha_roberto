# app/application/use_cases/products/get_product_stats.py
from app.domain.repositories.product_repository import ProductRepository
from app.domain.value_objects import ProductStats


class GetProductStatsUseCase:
    def __init__(self, products: ProductRepository) -> None:
        self.products = products

    def execute(self) -> ProductStats:
        activos = self.products.list_active()
        inactivos = self.products.count_inactive()
        sin_stock = sum(1 for p in activos if p.stock == 0)
        precios = [float(p.price) for p in activos]

        return ProductStats(
            total_active=len(activos),
            total_inactive=inactivos,
            out_of_stock=sin_stock,
            avg_price=round(sum(precios) / len(precios), 2) if precios else None,
            max_price=max((p.price for p in activos), default=None),
            min_price=min((p.price for p in activos), default=None),
            total_stock=sum(p.stock for p in activos),
        )