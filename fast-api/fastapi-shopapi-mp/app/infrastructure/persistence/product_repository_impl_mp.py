# app/infrastructure/persistence/product_repository_impl.py
from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.domain.entities.product_mp import Product
from app.domain.repositories.product_repository_mp import ProductFilters, ProductRepository
from app.domain.value_objects import Page
from app.infrastructure.db.models import CategoryModel, ProductModel
from app.infrastructure.persistence.mappers_mp import product_to_entity

ORDERING_FIELDS = {
    "name": ProductModel.name,
    "-name": ProductModel.name.desc(),
    "price": ProductModel.price,
    "-price": ProductModel.price.desc(),
    "stock": ProductModel.stock,
    "-stock": ProductModel.stock.desc(),
    "created_at": ProductModel.created_at,
    "-created_at": ProductModel.created_at.desc(),
}


class SqlAlchemyProductRepositoryMP(ProductRepository):
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, product_id: int) -> Product | None:
        model = self.db.get(ProductModel, product_id)
        return product_to_entity(model) if model else None

    def add(self, product: Product) -> Product:
        model = ProductModel(
            name=product.name,
            description=product.description,
            price=product.price,
            stock=product.stock,
            is_active=product.is_active,
            image=product.image,
            category_id=product.category_id,
        )
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return product_to_entity(model)

    def update(self, product: Product) -> Product:
        model = self.db.get(ProductModel, product.id)
        assert model is not None
        model.name = product.name
        model.description = product.description
        model.price = product.price
        model.stock = product.stock
        model.is_active = product.is_active
        model.image = product.image
        model.category_id = product.category_id
        self.db.commit()
        self.db.refresh(model)
        return product_to_entity(model)

    def delete(self, product: Product) -> None:
        model = self.db.get(ProductModel, product.id)
        if model is not None:
            self.db.delete(model)
            self.db.commit()

    def _paginate(self, stmt, page: int, page_size: int) -> Page[Product]:
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        offset = (page - 1) * page_size
        models = self.db.scalars(stmt.offset(offset).limit(page_size)).all()
        return Page(
            items=[product_to_entity(m) for m in models],
            total=total,
            page=page,
            page_size=page_size,
        )

    def list(self, filters: ProductFilters, page: int, page_size: int) -> Page[Product]:
        stmt = select(ProductModel).options(joinedload(ProductModel.category))
        needs_join = bool(filters.category_name or filters.search)
        if needs_join:
            stmt = stmt.outerjoin(CategoryModel, ProductModel.category_id == CategoryModel.id)

        if filters.name:
            stmt = stmt.where(ProductModel.name.ilike(f"%{filters.name}%"))
        if filters.price_min is not None:
            stmt = stmt.where(ProductModel.price >= filters.price_min)
        if filters.price_max is not None:
            stmt = stmt.where(ProductModel.price <= filters.price_max)
        if filters.stock_min is not None:
            stmt = stmt.where(ProductModel.stock >= filters.stock_min)
        if filters.stock_max is not None:
            stmt = stmt.where(ProductModel.stock <= filters.stock_max)
        if filters.category_id is not None:
            stmt = stmt.where(ProductModel.category_id == filters.category_id)
        if filters.category_name:
            stmt = stmt.where(CategoryModel.name.ilike(f"%{filters.category_name}%"))
        if filters.is_active is not None:
            stmt = stmt.where(ProductModel.is_active == filters.is_active)
        if filters.search:
            patron = f"%{filters.search}%"
            stmt = stmt.where(
                or_(
                    ProductModel.name.ilike(patron),
                    ProductModel.description.ilike(patron),
                    CategoryModel.name.ilike(patron),
                )
            )

        stmt = stmt.order_by(ORDERING_FIELDS.get(filters.ordering or "", ProductModel.name))
        return self._paginate(stmt, page, page_size)

    def list_available(self, page: int, page_size: int) -> Page[Product]:
        stmt = (
            select(ProductModel)
            .options(joinedload(ProductModel.category))
            .where(ProductModel.stock > 0, ProductModel.is_active.is_(True))
            .order_by(ProductModel.name)
        )
        return self._paginate(stmt, page, page_size)

    def list_active_by_category(self, category_id: int, page: int, page_size: int) -> Page[Product]:
        stmt = (
            select(ProductModel)
            .options(joinedload(ProductModel.category))
            .where(ProductModel.category_id == category_id, ProductModel.is_active.is_(True))
            .order_by(ProductModel.name)
        )
        return self._paginate(stmt, page, page_size)

    def count_active_by_category(self, category_id: int) -> int:
        return (
            self.db.scalar(
                select(func.count())
                .select_from(ProductModel)
                .where(
                    ProductModel.category_id == category_id,
                    ProductModel.is_active.is_(True),
                )
            )
            or 0
        )

    def list_active(self) -> list[Product]:
        models = self.db.scalars(
            select(ProductModel)
            .options(joinedload(ProductModel.category))
            .where(ProductModel.is_active.is_(True))
        ).all()
        return [product_to_entity(m) for m in models]

    def count_inactive(self) -> int:
        return (
            self.db.scalar(
                select(func.count())
                .select_from(ProductModel)
                .where(ProductModel.is_active.is_(False))
            )
            or 0
        )
