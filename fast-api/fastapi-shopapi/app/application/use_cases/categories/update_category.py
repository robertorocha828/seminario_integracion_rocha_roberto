# app/application/use_cases/categories/update_category.py
from typing import Any

from app.application.use_cases.categories.dtos import CategoryView
from app.domain.exceptions import FieldValidationError, NotFoundError
from app.domain.repositories.category_repository import CategoryRepository
from app.domain.repositories.product_repository import ProductRepository
from app.domain.services.slugifier import slugify


class UpdateCategoryUseCase:
    """PATCH: solo aplica los campos presentes en `changes` (como
    `model_dump(exclude_unset=True)` del lado de presentación)."""

    def __init__(self, categories: CategoryRepository, products: ProductRepository) -> None:
        self.categories = categories
        self.products = products

    def execute(self, category_id: int, changes: dict[str, Any]) -> CategoryView:
        categoria = self.categories.get_by_id(category_id)
        if categoria is None:
            raise NotFoundError("Not found.")

        if "name" in changes and not self._nombre_disponible(changes["name"], category_id):
            raise FieldValidationError({"name": ["A category with this name already exists."]})

        if "slug" in changes and changes["slug"]:
            changes["slug"] = slugify(changes["slug"])

        for campo, valor in changes.items():
            setattr(categoria, campo, valor)

        actualizada = self.categories.update(categoria)
        return CategoryView(actualizada, self.products.count_active_by_category(category_id))

    def _nombre_disponible(self, name: str, exclude_id: int) -> bool:
        return not self.categories.exists_by_name(name, exclude_id=exclude_id)