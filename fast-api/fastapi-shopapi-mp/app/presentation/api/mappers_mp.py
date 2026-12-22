"""Traduce entidades/vistas de aplicación a los esquemas Pydantic de
respuesta. Construir URLs absolutas de media (que necesitan `MEDIA_URL`) es
un detalle de infraestructura/configuración — por eso vive aquí y no en el
dominio."""


from app.application.use_cases.categories.dtos_mp import CategoryView
from app.domain.entities.product_mp import Product
from app.domain.entities.user_mp import User
from app.infrastructure.config_mp import settings
from app.presentation.api.schemas.categories_mp import CategoryOut
from app.presentation.api.schemas.products_mp import ProductSummaryOut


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