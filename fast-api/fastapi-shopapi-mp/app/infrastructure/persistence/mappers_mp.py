# app/infrastructure/persistence/mappers.py
"""Traducción entre modelos ORM (infraestructura) y entidades de dominio."""

from app.domain.entities.blacklisted_token_mp import BlacklistedToken
from app.domain.entities.category_mp import Category
from app.domain.entities.order_mp import Order, OrderItem
from app.domain.entities.password_reset_token_mp import PasswordResetToken
from app.domain.entities.product_mp import Product
from app.domain.entities.user_mp import User
from app.infrastructure.db.models import (
    BlacklistedTokenModel,
    CategoryModel,
    OrderItemModel,
    OrderModel,
    PasswordResetTokenModel,
    ProductModel,
    UserModel,
)


def user_to_entity(model: UserModel) -> User:
    return User(
        id=model.id,
        username=model.username,
        email=model.email,
        hashed_password=model.hashed_password,
        first_name=model.first_name,
        last_name=model.last_name,
        is_staff=model.is_staff,
        is_active=model.is_active,
        date_joined=model.date_joined,
        avatar=model.avatar,
    )


def category_to_entity(model: CategoryModel) -> Category:
    return Category(
        id=model.id,
        name=model.name,
        slug=model.slug,
        description=model.description,
        is_active=model.is_active,
        created_at=model.created_at,
    )


def product_to_entity(model: ProductModel, *, with_category: bool = True) -> Product:
    return Product(
        id=model.id,
        name=model.name,
        description=model.description,
        price=model.price,
        stock=model.stock,
        is_active=model.is_active,
        image=model.image,
        category_id=model.category_id,
        category=category_to_entity(model.category) if with_category and model.category else None,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def order_item_to_entity(model: OrderItemModel) -> OrderItem:
    return OrderItem(
        id=model.id,
        order_id=model.order_id,
        product_id=model.product_id,
        quantity=model.quantity,
        unit_price=model.unit_price,
        product=product_to_entity(model.product) if model.product else None,
    )


def order_to_entity(model: OrderModel) -> Order:
    return Order(
        id=model.id,
        user_id=model.user_id,
        status=model.status,
        total=model.total,
        created_at=model.created_at,
        updated_at=model.updated_at,
        user=user_to_entity(model.user) if model.user else None,
        items=[order_item_to_entity(item) for item in model.items],
    )


def password_reset_token_to_entity(model: PasswordResetTokenModel) -> PasswordResetToken:
    return PasswordResetToken(
        id=model.id,
        user_id=model.user_id,
        token_hash=model.token_hash,
        expires_at=model.expires_at,
        created_at=model.created_at,
        used_at=model.used_at,
    )


def blacklisted_token_to_entity(model: BlacklistedTokenModel) -> BlacklistedToken:
    return BlacklistedToken(id=model.id, jti=model.jti, blacklisted_at=model.blacklisted_at)