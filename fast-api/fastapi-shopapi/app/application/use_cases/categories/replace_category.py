# app/application/use_cases/categories/replace_category.py
from app.application.use_cases.categories.dtos import CategoryView
from app.domain.exceptions import FieldValidationError, NotFoundError
from app.domain.repositories.category_repository import CategoryRepository
from app.domain.repositories.product_repository import ProductRepository
from app.domain.services.slugifier import slugify


class ReplaceCategoryUseCase:
    def __init__(self, categories: CategoryRepository, products: ProductRepository) -> None:
        self.categories = categories
        self.products = products

    def execute(
        self, category_id: int, name: str, slug: str, description: str, is_active: bool
    ) -> CategoryView:
        categoria = self.categories.get_by_id(category_id)
        if categoria is None:
            raise NotFoundError("Not found.")

        if self.categories.exists_by_name(name, exclude_id=category_id):
            raise FieldValidationError({"name": ["A category with this name already exists."]})

        categoria.name = name
        categoria.slug = slugify(slug)
        categoria.description = description
        categoria.is_active = is_active

        actualizada = self.categories.update(categoria)
        return CategoryView(actualizada, self.products.count_active_by_category(category_id))