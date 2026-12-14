# app/application/use_cases/categories/create_category.py
from app.application.use_cases.categories.dtos import CategoryView
from app.domain.entities.category import Category
from app.domain.exceptions import FieldValidationError, PlainDetailError
from app.domain.repositories.category_repository import CategoryRepository
from app.domain.services.slugifier import slugify


class CreateCategoryUseCase:
    def __init__(self, categories: CategoryRepository) -> None:
        self.categories = categories

    def execute(
        self, name: str, slug: str | None, description: str, is_active: bool
    ) -> CategoryView:
        if self.categories.exists_by_name(name):
            raise FieldValidationError({"name": ["A category with this name already exists."]})

        slug_final = slugify(slug) if slug else slugify(name)
        if self.categories.exists_by_slug(slug_final):
            raise PlainDetailError("A category with this slug already exists.")

        creada = self.categories.add(
            Category(id=None, name=name, slug=slug_final, description=description, is_active=is_active)
        )
        return CategoryView(creada, total_products=0)