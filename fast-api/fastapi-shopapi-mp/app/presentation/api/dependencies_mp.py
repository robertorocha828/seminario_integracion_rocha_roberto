"""Composition root: aquí, y solo aquí, se conectan las implementaciones
concretas (SQLAlchemy, bcrypt, JWT...) con los casos de uso que dependen de
sus interfaces. Los routers no instancian nada directamente."""

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.application.use_cases.auth.confirm_password_reset_mp import ConfirmPasswordResetUseCase
from app.application.use_cases.auth.login_mp import LoginUseCase
from app.application.use_cases.auth.logout_mp import LogoutUseCase
from app.application.use_cases.auth.refresh_token_mp import RefreshTokenUseCase
from app.application.use_cases.auth.register_user_mp import RegisterUserUseCase
from app.application.use_cases.auth.request_password_reset_mp import RequestPasswordResetUseCase
from app.application.use_cases.auth.resolve_current_user_mp import ResolveCurrentUserUseCase
from app.application.use_cases.auth.verify_token_mp import VerifyTokenUseCase
from app.application.use_cases.categories.create_category_mp import CreateCategoryUseCase
from app.application.use_cases.categories.delete_category_mp import DeleteCategoryUseCase
from app.application.use_cases.categories.get_category_mp import GetCategoryUseCase
from app.application.use_cases.categories.get_category_stats_mp import GetCategoryStatsUseCase
from app.application.use_cases.categories.list_categories_mp import ListCategoriesUseCase
from app.application.use_cases.categories.list_category_products_mp import ListCategoryProductsUseCase
from app.application.use_cases.categories.replace_category_mp import ReplaceCategoryUseCase
from app.application.use_cases.categories.update_category_mp import UpdateCategoryUseCase
from app.domain.entities.user_mp import User
from app.domain.exceptions import PermissionDeniedError
from app.domain.repositories.category_repository_mp import CategoryRepository
from app.domain.repositories.password_reset_repository_mp import PasswordResetRepository
from app.domain.repositories.product_repository_mp import ProductRepository
from app.domain.repositories.token_blacklist_repository_mp import TokenBlacklistRepository
from app.domain.repositories.user_repository_mp import UserRepository
from app.domain.services.email_sender_mp import EmailSender
from app.domain.services.password_hasher_mp import PasswordHasher
from app.domain.services.token_service_mp import TokenService
from app.infrastructure.config_mp import settings
from app.infrastructure.db.database_mp import get_db
from app.infrastructure.email.console_smtp_email_sender_mp import ConsoleSmtpEmailSenderMP
from app.infrastructure.persistence.category_repository_impl_mp import SqlAlchemyCategoryRepositoryMP
from app.infrastructure.persistence.password_reset_repository_impl_mp import (
    SqlAlchemyPasswordResetRepositoryMP,
)
from app.infrastructure.persistence.product_repository_impl_mp import SqlAlchemyProductRepositoryMP
from app.infrastructure.persistence.token_blacklist_repository_impl_mp import (
    SqlAlchemyTokenBlacklistRepositoryMP,
)
from app.infrastructure.persistence.user_repository_impl_mp import SqlAlchemyUserRepositoryMP
from app.infrastructure.security.bcrypt_password_hasher_mp import BcryptPasswordHasherMP
from app.infrastructure.security.jose_token_service_mp import JoseTokenServiceMP

_bearer_scheme = HTTPBearer()

__all__ = ["get_db"]

# ── Servicios (sin estado por-request, se pueden instanciar una sola vez) ──

_password_hasher = BcryptPasswordHasherMP()
_token_service = JoseTokenServiceMP()
_email_sender = ConsoleSmtpEmailSenderMP()


def get_password_hasher() -> PasswordHasher:
    return _password_hasher


def get_token_service() -> TokenService:
    return _token_service


def get_email_sender() -> EmailSender:
    return _email_sender


# ── Repositorios (dependen de la sesión de BD, una por request) ───────────


def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:
    return SqlAlchemyUserRepositoryMP(db)


def get_token_blacklist_repository(db: Session = Depends(get_db)) -> TokenBlacklistRepository:
    return SqlAlchemyTokenBlacklistRepositoryMP(db)


def get_password_reset_repository(db: Session = Depends(get_db)) -> PasswordResetRepository:
    return SqlAlchemyPasswordResetRepositoryMP(db)


def get_category_repository(db: Session = Depends(get_db)) -> CategoryRepository:
    return SqlAlchemyCategoryRepositoryMP(db)


def get_product_repository(db: Session = Depends(get_db)) -> ProductRepository:
    return SqlAlchemyProductRepositoryMP(db)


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