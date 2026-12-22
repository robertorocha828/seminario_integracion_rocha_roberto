# app/infrastructure/persistence/category_repository_impl.py
from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.domain.entities.category_mp import Category
from app.domain.repositories.category_repository_mp import CategoryFilters, CategoryRepository
from app.domain.value_objects import Page
from app.infrastructure.db.models import CategoryModel
from app.infrastructure.persistence.mappers_mp import category_to_entity

ORDERING_FIELDS = {
    "name": CategoryModel.name,
    "-name": CategoryModel.name.desc(),
    "created_at": CategoryModel.created_at,
    "-created_at": CategoryModel.created_at.desc(),
}


class SqlAlchemyCategoryRepositoryMP(CategoryRepository):
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, category_id: int) -> Category | None:
        model = self.db.get(CategoryModel, category_id)
        return category_to_entity(model) if model else None

    def exists_by_name(self, name: str, exclude_id: int | None = None) -> bool:
        stmt = select(CategoryModel.id).where(func.lower(CategoryModel.name) == name.lower())
        if exclude_id is not None:
            stmt = stmt.where(CategoryModel.id != exclude_id)
        return self.db.scalar(stmt) is not None

    def exists_by_slug(self, slug: str, exclude_id: int | None = None) -> bool:
        stmt = select(CategoryModel.id).where(CategoryModel.slug == slug)
        if exclude_id is not None:
            stmt = stmt.where(CategoryModel.id != exclude_id)
        return self.db.scalar(stmt) is not None

    def add(self, category: Category) -> Category:
        model = CategoryModel(
            name=category.name,
            slug=category.slug,
            description=category.description,
            is_active=category.is_active,
        )
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return category_to_entity(model)

    def update(self, category: Category) -> Category:
        model = self.db.get(CategoryModel, category.id)
        assert model is not None
        model.name = category.name
        model.slug = category.slug
        model.description = category.description
        model.is_active = category.is_active
        self.db.commit()
        self.db.refresh(model)
        return category_to_entity(model)

    def delete(self, category: Category) -> None:
        model = self.db.get(CategoryModel, category.id)
        if model is not None:
            self.db.delete(model)
            self.db.commit()

    def list(self, filters: CategoryFilters, page: int, page_size: int) -> Page[Category]:
        stmt = select(CategoryModel)

        if filters.name:
            stmt = stmt.where(CategoryModel.name.ilike(f"%{filters.name}%"))
        if filters.is_active is not None:
            stmt = stmt.where(CategoryModel.is_active == filters.is_active)
        if filters.search:
            patron = f"%{filters.search}%"
            stmt = stmt.where(
                or_(CategoryModel.name.ilike(patron), CategoryModel.description.ilike(patron))
            )

        stmt = stmt.order_by(ORDERING_FIELDS.get(filters.ordering or "", CategoryModel.name))

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        offset = (page - 1) * page_size
        models = self.db.scalars(stmt.offset(offset).limit(page_size)).all()

        return Page(
            items=[category_to_entity(m) for m in models],
            total=total,
            page=page,
            page_size=page_size,
        )

    def list_all(self) -> list[Category]:
        models = self.db.scalars(select(CategoryModel)).all()
        return [category_to_entity(m) for m in models]
