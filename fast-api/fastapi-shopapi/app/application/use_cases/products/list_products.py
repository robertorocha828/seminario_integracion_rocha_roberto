# app/application/use_cases/products/list_products.py
from app.application.use_cases.products.common import to_view
from app.application.use_cases.products.dtos import ProductView
from app.domain.repositories.product_repository import ProductFilters, ProductRepository
from app.domain.value_objects import Page


class ListProductsUseCase:
    def __init__(self, products: ProductRepository) -> None:
        self.products = products

    def execute(self, filters: ProductFilters, page: int, page_size: int) -> Page[ProductView]:
        pagina = self.products.list(filters, page, page_size)
        vistas = [to_view(p, self.products) for p in pagina.items]
        return Page(items=vistas, total=pagina.total, page=page, page_size=page_size)


class ListAvailableProductsUseCase:
    def __init__(self, products: ProductRepository) -> None:
        self.products = products

    def execute(self, page: int, page_size: int) -> Page[ProductView]:
        pagina = self.products.list_available(page, page_size)
        vistas = [to_view(p, self.products) for p in pagina.items]
        return Page(items=vistas, total=pagina.total, page=page, page_size=page_size)