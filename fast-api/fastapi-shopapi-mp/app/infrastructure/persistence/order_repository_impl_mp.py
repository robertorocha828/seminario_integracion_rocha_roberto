# app/infrastructure/persistence/order_repository_impl.py
from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.domain.entities.order_mp import Order
from app.domain.repositories.order_repository_mp import OrderFilters, OrderRepository
from app.domain.value_objects import Page
from app.infrastructure.db.models import OrderItemModel, OrderModel
from app.infrastructure.persistence.mappers_mp import order_to_entity

ORDERING_FIELDS = {
    "created_at": OrderModel.created_at,
    "-created_at": OrderModel.created_at.desc(),
    "total": OrderModel.total,
    "-total": OrderModel.total.desc(),
}

_LOAD_OPTIONS = (
    joinedload(OrderModel.user),
    joinedload(OrderModel.items).joinedload(OrderItemModel.product),
)


class SqlAlchemyOrderRepositoryMP(OrderRepository):
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, order_id: int) -> Order | None:
        model = self.db.scalar(
            select(OrderModel).options(*_LOAD_OPTIONS).where(OrderModel.id == order_id)
        )
        return order_to_entity(model) if model else None

    def add(self, order: Order) -> Order:
        model = OrderModel(user_id=order.user_id, status=order.status, total=order.total)
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return self.get_by_id(model.id)  # type: ignore[return-value]

    def update(self, order: Order) -> Order:
        model = self.db.get(OrderModel, order.id)
        assert model is not None
        model.status = order.status
        model.total = order.total

        existentes = {item.id: item for item in model.items}
        ids_deseados = {item.id for item in order.items if item.id is not None}
        for item_id, item_model in list(existentes.items()):
            if item_id not in ids_deseados:
                self.db.delete(item_model)

        for item in order.items:
            if item.id is not None and item.id in existentes:
                item_model = existentes[item.id]
                item_model.quantity = item.quantity
                item_model.unit_price = item.unit_price
            else:
                nuevo = OrderItemModel(
                    order_id=model.id,
                    product_id=item.product_id,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                )
                self.db.add(nuevo)

        self.db.commit()
        return self.get_by_id(model.id)  # type: ignore[return-value]

    def delete(self, order: Order) -> None:
        model = self.db.get(OrderModel, order.id)
        if model is not None:
            self.db.delete(model)
            self.db.commit()

    def list(self, filters: OrderFilters, page: int, page_size: int) -> Page[Order]:
        stmt = select(OrderModel).options(*_LOAD_OPTIONS)

        if filters.user_id is not None:
            stmt = stmt.where(OrderModel.user_id == filters.user_id)
        if filters.status:
            stmt = stmt.where(OrderModel.status == filters.status)
        if filters.from_date is not None:
            stmt = stmt.where(func.date(OrderModel.created_at) >= filters.from_date)
        if filters.to_date is not None:
            stmt = stmt.where(func.date(OrderModel.created_at) <= filters.to_date)

        orden = ORDERING_FIELDS.get(filters.ordering or "", OrderModel.created_at.desc())
        stmt = stmt.order_by(orden)

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        offset = (page - 1) * page_size
        models = self.db.scalars(stmt.offset(offset).limit(page_size)).unique().all()

        return Page(
            items=[order_to_entity(m) for m in models],
            total=total,
            page=page,
            page_size=page_size,
        )

    def list_all(self) -> list[Order]:
        models = self.db.scalars(select(OrderModel).options(*_LOAD_OPTIONS)).unique().all()
        return [order_to_entity(m) for m in models]

    def count_by_user(self, user_id: int) -> int:
        return (
            self.db.scalar(
                select(func.count()).select_from(OrderModel).where(OrderModel.user_id == user_id)
            )
            or 0
        )
