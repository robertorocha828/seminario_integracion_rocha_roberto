# app/presentation/api/dependencies.py
"""Composition root: aquí, y solo aquí, se conectan las implementaciones
concretas (SQLAlchemy, bcrypt, JWT...) con los casos de uso que dependen de
sus interfaces. Los routers no instancian nada directamente."""

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.application.use_cases.auth.confirm_password_reset import ConfirmPasswordResetUseCase
from app.application.use_cases.auth.login import LoginUseCase
from app.application.use_cases.auth.logout import LogoutUseCase
from app.application.use_cases.auth.refresh_token import RefreshTokenUseCase
from app.application.use_cases.auth.register_user import RegisterUserUseCase
from app.application.use_cases.auth.request_password_reset import RequestPasswordResetUseCase
from app.application.use_cases.auth.resolve_current_user import ResolveCurrentUserUseCase
from app.application.use_cases.auth.verify_token import VerifyTokenUseCase
from app.application.use_cases.categories.create_category import CreateCategoryUseCase
from app.application.use_cases.categories.delete_category import DeleteCategoryUseCase
from app.application.use_cases.categories.get_category import GetCategoryUseCase
from app.application.use_cases.categories.get_category_stats import GetCategoryStatsUseCase
from app.application.use_cases.categories.list_categories import ListCategoriesUseCase
from app.application.use_cases.categories.list_category_products import (
    ListCategoryProductsUseCase,
)
from app.application.use_cases.categories.replace_category import ReplaceCategoryUseCase
from app.application.use_cases.categories.update_category import UpdateCategoryUseCase
from app.application.use_cases.orders.add_item import AddItemUseCase
from app.application.use_cases.orders.confirm_order import ConfirmOrderUseCase
from app.application.use_cases.orders.create_order import CreateOrderUseCase
from app.application.use_cases.orders.delete_order import DeleteOrderUseCase
from app.application.use_cases.orders.get_order import GetOrderUseCase
from app.application.use_cases.products.create_product import CreateProductUseCase
from app.application.use_cases.products.delete_product import DeleteProductUseCase
from app.application.use_cases.products.get_product import GetProductUseCase
from app.application.use_cases.products.get_product_stats import GetProductStatsUseCase
from app.application.use_cases.products.list_products import (
    ListAvailableProductsUseCase,
    ListProductsUseCase,
)
from app.application.use_cases.products.replace_product import ReplaceProductUseCase
from app.application.use_cases.products.restock_product import RestockProductUseCase
from app.application.use_cases.products.update_product import UpdateProductUseCase
from app.domain.entities.user import User
from app.domain.exceptions import PermissionDeniedError
from app.domain.repositories.category_repository import CategoryRepository
from app.domain.repositories.order_repository import OrderRepository
from app.domain.repositories.password_reset_repository import PasswordResetRepository
from app.domain.repositories.product_repository import ProductRepository
from app.domain.repositories.token_blacklist_repository import TokenBlacklistRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.services.email_sender import EmailSender
from app.domain.services.image_storage import ImageStorage
from app.domain.services.password_hasher import PasswordHasher
from app.domain.services.token_service import TokenService
from app.infrastructure.config import settings
from app.infrastructure.db.database import get_db
from app.infrastructure.email.console_smtp_email_sender import ConsoleSmtpEmailSender
from app.infrastructure.persistence.category_repository_impl import SqlAlchemyCategoryRepository
from app.infrastructure.persistence.order_repository_impl import SqlAlchemyOrderRepository
from app.infrastructure.persistence.password_reset_repository_impl import (
    SqlAlchemyPasswordResetRepository,
)
from app.infrastructure.persistence.product_repository_impl import SqlAlchemyProductRepository
from app.infrastructure.persistence.token_blacklist_repository_impl import (
    SqlAlchemyTokenBlacklistRepository,
)
from app.infrastructure.persistence.user_repository_impl import SqlAlchemyUserRepository
from app.infrastructure.security.bcrypt_password_hasher import BcryptPasswordHasher
from app.infrastructure.security.jose_token_service import JoseTokenService
from app.infrastructure.storage.local_image_storage import LocalImageStorage

from app.application.use_cases.orders.get_order_stats import GetOrderStatsUseCase
from app.application.use_cases.orders.list_orders import ListOrdersUseCase
from app.application.use_cases.orders.update_order_status import UpdateOrderStatusUseCase

from app.application.use_cases.users.change_password import ChangePasswordUseCase
from app.application.use_cases.users.get_profile import GetProfileUseCase
from app.application.use_cases.users.update_profile import UpdateProfileUseCase

from app.application.use_cases.users.create_user import CreateUserUseCase
from app.application.use_cases.users.delete_user import DeleteUserUseCase
from app.application.use_cases.users.get_user import GetUserUseCase
from app.application.use_cases.users.get_user_stats import GetUserStatsUseCase
from app.application.use_cases.users.list_users import ListUsersUseCase
from app.application.use_cases.users.replace_user import ReplaceUserUseCase
from app.application.use_cases.users.toggle_user_active import ToggleUserActiveUseCase
from app.application.use_cases.users.update_user import UpdateUserUseCase

from app.application.use_cases.emails.build_notification_recipients import (
    BuildNotificationRecipientsUseCase,
)
from app.application.use_cases.emails.dispatch_notification_emails import (
    DispatchNotificationEmailsUseCase,
)

_bearer_scheme = HTTPBearer()

__all__ = ["get_db"]

# ── Servicios (sin estado por-request, se pueden instanciar una sola vez) ──

_password_hasher = BcryptPasswordHasher()
_token_service = JoseTokenService()
_email_sender = ConsoleSmtpEmailSender()
_image_storage = LocalImageStorage()


def get_password_hasher() -> PasswordHasher:
    return _password_hasher


def get_token_service() -> TokenService:
    return _token_service


def get_email_sender() -> EmailSender:
    return _email_sender


def get_image_storage() -> ImageStorage:
    return _image_storage


# ── Repositorios (dependen de la sesión de BD, una por request) ───────────


def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:
    return SqlAlchemyUserRepository(db)


def get_token_blacklist_repository(db: Session = Depends(get_db)) -> TokenBlacklistRepository:
    return SqlAlchemyTokenBlacklistRepository(db)


def get_password_reset_repository(db: Session = Depends(get_db)) -> PasswordResetRepository:
    return SqlAlchemyPasswordResetRepository(db)


def get_category_repository(db: Session = Depends(get_db)) -> CategoryRepository:
    return SqlAlchemyCategoryRepository(db)


def get_product_repository(db: Session = Depends(get_db)) -> ProductRepository:
    return SqlAlchemyProductRepository(db)


def get_order_repository(db: Session = Depends(get_db)) -> OrderRepository:
    return SqlAlchemyOrderRepository(db)


# ── Casos de uso ────────────────────────────────────────────────────────


def get_register_use_case(
    users: UserRepository = Depends(get_user_repository),
    hasher: PasswordHasher = Depends(get_password_hasher),
    tokens: TokenService = Depends(get_token_service),
) -> RegisterUserUseCase:
    return RegisterUserUseCase(users, hasher, tokens)


def get_login_use_case(
    users: UserRepository = Depends(get_user_repository),
    hasher: PasswordHasher = Depends(get_password_hasher),
    tokens: TokenService = Depends(get_token_service),
) -> LoginUseCase:
    return LoginUseCase(users, hasher, tokens)


def get_resolve_current_user_use_case(
    users: UserRepository = Depends(get_user_repository),
    tokens: TokenService = Depends(get_token_service),
) -> ResolveCurrentUserUseCase:
    return ResolveCurrentUserUseCase(users, tokens)


def get_refresh_token_use_case(
    users: UserRepository = Depends(get_user_repository),
    blacklist: TokenBlacklistRepository = Depends(get_token_blacklist_repository),
    tokens: TokenService = Depends(get_token_service),
) -> RefreshTokenUseCase:
    return RefreshTokenUseCase(users, blacklist, tokens)


def get_verify_token_use_case(
    blacklist: TokenBlacklistRepository = Depends(get_token_blacklist_repository),
    tokens: TokenService = Depends(get_token_service),
) -> VerifyTokenUseCase:
    return VerifyTokenUseCase(blacklist, tokens)


def get_logout_use_case(
    blacklist: TokenBlacklistRepository = Depends(get_token_blacklist_repository),
    tokens: TokenService = Depends(get_token_service),
) -> LogoutUseCase:
    return LogoutUseCase(blacklist, tokens)


def get_request_password_reset_use_case(
    users: UserRepository = Depends(get_user_repository),
    reset_tokens: PasswordResetRepository = Depends(get_password_reset_repository),
) -> RequestPasswordResetUseCase:
    return RequestPasswordResetUseCase(
        users, reset_tokens, frontend_url=settings.FRONTEND_URL, debug=settings.debug
    )


def get_confirm_password_reset_use_case(
    users: UserRepository = Depends(get_user_repository),
    reset_tokens: PasswordResetRepository = Depends(get_password_reset_repository),
    hasher: PasswordHasher = Depends(get_password_hasher),
) -> ConfirmPasswordResetUseCase:
    return ConfirmPasswordResetUseCase(users, reset_tokens, hasher)


def get_list_categories_use_case(
    categories: CategoryRepository = Depends(get_category_repository),
    products: ProductRepository = Depends(get_product_repository),
) -> ListCategoriesUseCase:
    return ListCategoriesUseCase(categories, products)


def get_create_category_use_case(
    categories: CategoryRepository = Depends(get_category_repository),
) -> CreateCategoryUseCase:
    return CreateCategoryUseCase(categories)


def get_get_category_use_case(
    categories: CategoryRepository = Depends(get_category_repository),
    products: ProductRepository = Depends(get_product_repository),
) -> GetCategoryUseCase:
    return GetCategoryUseCase(categories, products)


def get_update_category_use_case(
    categories: CategoryRepository = Depends(get_category_repository),
    products: ProductRepository = Depends(get_product_repository),
) -> UpdateCategoryUseCase:
    return UpdateCategoryUseCase(categories, products)


def get_replace_category_use_case(
    categories: CategoryRepository = Depends(get_category_repository),
    products: ProductRepository = Depends(get_product_repository),
) -> ReplaceCategoryUseCase:
    return ReplaceCategoryUseCase(categories, products)


def get_delete_category_use_case(
    categories: CategoryRepository = Depends(get_category_repository),
) -> DeleteCategoryUseCase:
    return DeleteCategoryUseCase(categories)


def get_category_stats_use_case(
    categories: CategoryRepository = Depends(get_category_repository),
    products: ProductRepository = Depends(get_product_repository),
) -> GetCategoryStatsUseCase:
    return GetCategoryStatsUseCase(categories, products)


def get_list_category_products_use_case(
    categories: CategoryRepository = Depends(get_category_repository),
    products: ProductRepository = Depends(get_product_repository),
) -> ListCategoryProductsUseCase:
    return ListCategoryProductsUseCase(categories, products)


def get_list_available_products_use_case(
    products: ProductRepository = Depends(get_product_repository),
) -> ListAvailableProductsUseCase:
    return ListAvailableProductsUseCase(products)


def get_list_products_use_case(
    products: ProductRepository = Depends(get_product_repository),
) -> ListProductsUseCase:
    return ListProductsUseCase(products)


def get_product_stats_use_case(
    products: ProductRepository = Depends(get_product_repository),
) -> GetProductStatsUseCase:
    return GetProductStatsUseCase(products)


def get_create_product_use_case(
    products: ProductRepository = Depends(get_product_repository),
    categories: CategoryRepository = Depends(get_category_repository),
) -> CreateProductUseCase:
    return CreateProductUseCase(products, categories)


def get_get_product_use_case(
    products: ProductRepository = Depends(get_product_repository),
) -> GetProductUseCase:
    return GetProductUseCase(products)


def get_update_product_use_case(
    products: ProductRepository = Depends(get_product_repository),
    images: ImageStorage = Depends(get_image_storage),
) -> UpdateProductUseCase:
    return UpdateProductUseCase(products, images)


def get_restock_product_use_case(
    products: ProductRepository = Depends(get_product_repository),
) -> RestockProductUseCase:
    return RestockProductUseCase(products)


def get_replace_product_use_case(
    products: ProductRepository = Depends(get_product_repository),
    categories: CategoryRepository = Depends(get_category_repository),
) -> ReplaceProductUseCase:
    return ReplaceProductUseCase(products, categories)


def get_delete_product_use_case(
    products: ProductRepository = Depends(get_product_repository),
) -> DeleteProductUseCase:
    return DeleteProductUseCase(products)


def get_create_order_use_case(
    orders: OrderRepository = Depends(get_order_repository),
) -> CreateOrderUseCase:
    return CreateOrderUseCase(orders)


def get_get_order_use_case(
    orders: OrderRepository = Depends(get_order_repository),
) -> GetOrderUseCase:
    return GetOrderUseCase(orders)


def get_delete_order_use_case(
    orders: OrderRepository = Depends(get_order_repository),
) -> DeleteOrderUseCase:
    return DeleteOrderUseCase(orders)


def get_add_item_use_case(
    orders: OrderRepository = Depends(get_order_repository),
    products: ProductRepository = Depends(get_product_repository),
) -> AddItemUseCase:
    return AddItemUseCase(orders, products)


def get_confirm_order_use_case(
    orders: OrderRepository = Depends(get_order_repository),
) -> ConfirmOrderUseCase:
    return ConfirmOrderUseCase(orders)

def get_list_orders_use_case(
    orders: OrderRepository = Depends(get_order_repository),
) -> ListOrdersUseCase:
    return ListOrdersUseCase(orders)


def get_order_stats_use_case(
    orders: OrderRepository = Depends(get_order_repository),
) -> GetOrderStatsUseCase:
    return GetOrderStatsUseCase(orders)


def get_update_order_status_use_case(
    orders: OrderRepository = Depends(get_order_repository),
) -> UpdateOrderStatusUseCase:
    return UpdateOrderStatusUseCase(orders)

def get_profile_use_case(
    orders: OrderRepository = Depends(get_order_repository),
) -> GetProfileUseCase:
    return GetProfileUseCase(orders)


def get_update_profile_use_case(
    users: UserRepository = Depends(get_user_repository),
    orders: OrderRepository = Depends(get_order_repository),
    images: ImageStorage = Depends(get_image_storage),
) -> UpdateProfileUseCase:
    return UpdateProfileUseCase(users, orders, images)


def get_change_password_use_case(
    users: UserRepository = Depends(get_user_repository),
    hasher: PasswordHasher = Depends(get_password_hasher),
) -> ChangePasswordUseCase:
    return ChangePasswordUseCase(users, hasher)

def get_user_stats_use_case(
    users: UserRepository = Depends(get_user_repository),
) -> GetUserStatsUseCase:
    return GetUserStatsUseCase(users)


def get_list_users_use_case(
    users: UserRepository = Depends(get_user_repository),
    orders: OrderRepository = Depends(get_order_repository),
) -> ListUsersUseCase:
    return ListUsersUseCase(users, orders)


def get_create_user_use_case(
    users: UserRepository = Depends(get_user_repository),
    orders: OrderRepository = Depends(get_order_repository),
    hasher: PasswordHasher = Depends(get_password_hasher),
) -> CreateUserUseCase:
    return CreateUserUseCase(users, orders, hasher)


def get_get_user_use_case(
    users: UserRepository = Depends(get_user_repository),
    orders: OrderRepository = Depends(get_order_repository),
) -> GetUserUseCase:
    return GetUserUseCase(users, orders)


def get_update_user_use_case(
    users: UserRepository = Depends(get_user_repository),
    orders: OrderRepository = Depends(get_order_repository),
) -> UpdateUserUseCase:
    return UpdateUserUseCase(users, orders)


def get_replace_user_use_case(
    users: UserRepository = Depends(get_user_repository),
    orders: OrderRepository = Depends(get_order_repository),
) -> ReplaceUserUseCase:
    return ReplaceUserUseCase(users, orders)


def get_delete_user_use_case(
    users: UserRepository = Depends(get_user_repository),
) -> DeleteUserUseCase:
    return DeleteUserUseCase(users)


def get_toggle_user_active_use_case(
    users: UserRepository = Depends(get_user_repository),
) -> ToggleUserActiveUseCase:
    return ToggleUserActiveUseCase(users)

def get_build_notification_recipients_use_case(
    users: UserRepository = Depends(get_user_repository),
) -> BuildNotificationRecipientsUseCase:
    return BuildNotificationRecipientsUseCase(users)


def get_dispatch_notification_emails_use_case(
    email_sender: EmailSender = Depends(get_email_sender),
) -> DispatchNotificationEmailsUseCase:
    return DispatchNotificationEmailsUseCase(email_sender)


# ── Dependencias de autenticación/autorización HTTP ────────────────────────


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
    use_case: ResolveCurrentUserUseCase = Depends(get_resolve_current_user_use_case),
) -> User:
    return use_case.execute(credentials.credentials)


def require_staff_user(usuario: User = Depends(get_current_user)) -> User:
    if not usuario.is_staff:
        raise PermissionDeniedError()
    return usuario


def staff_write_or_read(request: Request, usuario: User = Depends(get_current_user)) -> User:
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return usuario
    if not usuario.is_staff:
        raise PermissionDeniedError()
    return usuario