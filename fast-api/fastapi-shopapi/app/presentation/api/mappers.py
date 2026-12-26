# app/presentation/api/mappers.py
"""Traduce entidades/vistas de aplicación a los esquemas Pydantic de
respuesta. Construir URLs absolutas de media (que necesitan `MEDIA_URL`) es
un detalle de infraestructura/configuración — por eso vive aquí y no en el
dominio."""

from app.application.use_cases.categories.dtos import CategoryView
from app.domain.entities.product import Product
from app.domain.entities.user import User
from app.infrastructure.config import settings
from app.presentation.api.schemas.categories import CategoryOut
from app.presentation.api.schemas.products import ProductSummaryOut
from app.application.use_cases.products.dtos import ProductView
from app.presentation.api.schemas.products import ProductOut, ProductSummaryOut 
from app.domain.entities.order import Order
from app.presentation.api.schemas.orders import OrderItemOut, OrderOut
from app.application.use_cases.users.dtos import UserView
from app.presentation.api.schemas.users import UserAdminOut, UserProfileOut



def build_media_url(relative_path: str | None) -> str | None:
    if not relative_path:
        return None
    return f"{settings.MEDIA_URL}/{relative_path}"


def category_view_to_out(view: CategoryView) -> CategoryOut:
    c = view.category
    return CategoryOut(
        id=c.id,
        name=c.name,
        slug=c.slug,
        description=c.description,
        is_active=c.is_active,
        total_products=view.total_products,
        created_at=c.created_at,
    )


def product_to_summary_out(product: Product) -> ProductSummaryOut:
    return ProductSummaryOut(
        id=product.id,
        name=product.name,
        price=product.price,
        stock=product.stock,
        is_active=product.is_active,
        image_url=build_media_url(product.image),
    )


def user_avatar_url(user: User) -> str | None:
    return build_media_url(user.avatar)

def product_view_to_out(view: ProductView) -> ProductOut:
    p = view.product
    c = p.category
    return ProductOut(
        id=p.id,
        name=p.name,
        description=p.description,
        price=p.price,
        price_with_tax=p.price_with_tax,
        stock=p.stock,
        in_stock=p.in_stock,
        is_active=p.is_active,
        category=CategoryOut(
            id=c.id,
            name=c.name,
            slug=c.slug,
            description=c.description,
            is_active=c.is_active,
            total_products=view.category_total_products,
            created_at=c.created_at,
        ),
        image_url=build_media_url(p.image),
        created_at=p.created_at,
        updated_at=p.updated_at,
    )

def order_to_out(order: Order) -> OrderOut:
    return OrderOut(
        id=order.id,
        username=order.user.username if order.user else "",
        status=order.status,
        total=order.total,
        num_items=order.num_items,
        items=[
            OrderItemOut(
                id=item.id,
                product=product_to_summary_out(item.product) if item.product else None,
                quantity=item.quantity,
                unit_price=item.unit_price,
                subtotal=item.subtotal,
            )
            for item in order.items
        ],
        created_at=order.created_at,
        updated_at=order.updated_at,
    )

def _user_view_fields(view: UserView) -> dict:
    u = view.user
    return {
        "id": u.id,
        "username": u.username,
        "email": u.email,
        "first_name": u.first_name,
        "last_name": u.last_name,
        "is_staff": u.is_staff,
        "is_active": u.is_active,
        "date_joined": u.date_joined,
        "num_orders": view.num_orders,
        "avatar_url": build_media_url(u.avatar),
    }


def user_view_to_profile_out(view: UserView) -> UserProfileOut:
    return UserProfileOut(**_user_view_fields(view))


def user_view_to_admin_out(view: UserView) -> UserAdminOut:
    return UserAdminOut(**_user_view_fields(view))