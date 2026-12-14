# app/application/use_cases/categories/delete_category.py
from app.domain.exceptions import NotFoundError
from app.domain.repositories.category_repository import CategoryRepository


class DeleteCategoryUseCase:
    def __init__(self, categories: CategoryRepository) -> None:
        self.categories = categories

    def execute(self, category_id: int) -> None:
        categoria = self.categories.get_by_id(category_id)
        if categoria is None:
            raise NotFoundError("Not found.")
        self.categories.delete(categoria)