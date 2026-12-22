from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.domain.entities.category_mp import Category
from app.domain.entities.order_mp import Order, OrderItem
from app.domain.entities.password_reset_token_mp import PasswordResetToken
from app.domain.entities.product_mp import Product
from app.domain.entities.user_mp import User
from app.domain.repositories.category_repository_mp import CategoryFilters
from app.domain.repositories.product_repository_mp import ProductFilters
from app.infrastructure.persistence.category_repository_impl_mp import SqlAlchemyCategoryRepositoryMP
from app.infrastructure.persistence.order_repository_impl_mp import SqlAlchemyOrderRepositoryMP
from app.infrastructure.persistence.password_reset_repository_impl_mp import (
    SqlAlchemyPasswordResetRepositoryMP,
)
from app.infrastructure.persistence.product_repository_impl_mp import SqlAlchemyProductRepositoryMP
from app.infrastructure.persistence.token_blacklist_repository_impl_mp import (
    SqlAlchemyTokenBlacklistRepositoryMP,
)
from app.infrastructure.persistence.user_repository_impl_mp import SqlAlchemyUserRepositoryMP


def test_category_repository_crud_y_unicidad(db_session):
    repo = SqlAlchemyCategoryRepositoryMP(db_session)
    creada = repo.add(Category(id=None, name="Electrónica", slug="electronica"))
    assert creada.id is not None
    assert repo.exists_by_name("Electrónica") is True
    assert repo.exists_by_name("Electrónica", exclude_id=creada.id) is False
    page = repo.list(CategoryFilters(), page=1, page_size=10)
    assert page.total == 1


def test_product_repository_list_available(db_session):
    cat_repo = SqlAlchemyCategoryRepositoryMP(db_session)
    cat = cat_repo.add(Category(id=None, name="Hogar", slug="hogar"))

    prod_repo = SqlAlchemyProductRepositoryMP(db_session)
    disponible = prod_repo.add(
        Product(id=None, name="Lámpara", price=Decimal("20.00"), category_id=cat.id, stock=5)
    )
    prod_repo.add(
        Product(id=None, name="Agotado", price=Decimal("5.00"), category_id=cat.id, stock=0)
    )

    pagina = prod_repo.list_available(page=1, page_size=10)
    assert pagina.total == 1
    assert pagina.items[0].id == disponible.id

    todos = prod_repo.list(ProductFilters(), page=1, page_size=10)
    assert todos.total == 2
    assert prod_repo.count_active_by_category(cat.id) == 2


def test_user_repository_stats(db_session):
    repo = SqlAlchemyUserRepositoryMP(db_session)
    repo.add(
        User(
            id=None,
            username="ana",
            email="ana@test.com",
            hashed_password="x",
            date_joined=datetime.now(timezone.utc),
        )
    )
    repo.add(
        User(
            id=None,
            username="root",
            email="root@test.com",
            hashed_password="x",
            is_staff=True,
            date_joined=datetime.now(timezone.utc),
        )
    )
    stats = repo.get_stats()
    assert stats.total == 2
    assert stats.staff == 1
    assert repo.get_by_username("ana") is not None


def test_order_repository_add_item_y_recalcular_total(db_session):
    user_repo = SqlAlchemyUserRepositoryMP(db_session)
    user = user_repo.add(
        User(
            id=None,
            username="cliente",
            email="cliente@test.com",
            hashed_password="x",
            date_joined=datetime.now(timezone.utc),
        )
    )
    cat_repo = SqlAlchemyCategoryRepositoryMP(db_session)
    cat = cat_repo.add(Category(id=None, name="Ropa", slug="ropa"))
    prod_repo = SqlAlchemyProductRepositoryMP(db_session)
    producto = prod_repo.add(
        Product(id=None, name="Camisa", price=Decimal("15.00"), category_id=cat.id, stock=10)
    )

    order_repo = SqlAlchemyOrderRepositoryMP(db_session)
    orden = order_repo.add(Order(id=None, user_id=user.id))
    orden.items.append(
        OrderItem(id=None, order_id=orden.id, product_id=producto.id, quantity=2, unit_price=producto.price)
    )
    orden.recalculate_total()
    actualizada = order_repo.update(orden)

    assert actualizada.total == Decimal("30.00")
    assert actualizada.num_items == 1
    assert order_repo.count_by_user(user.id) == 1


def test_password_reset_repository_valido_y_usado(db_session):
    user_repo = SqlAlchemyUserRepositoryMP(db_session)
    user = user_repo.add(
        User(
            id=None,
            username="reset",
            email="reset@test.com",
            hashed_password="x",
            date_joined=datetime.now(timezone.utc),
        )
    )
    repo = SqlAlchemyPasswordResetRepositoryMP(db_session)
    ahora = datetime.now(timezone.utc)
    creado = repo.add(
        PasswordResetToken(
            id=None, user_id=user.id, token_hash="hash123", expires_at=ahora + timedelta(hours=1)
        )
    )
    assert repo.get_valid(user.id, "hash123", ahora) is not None
    creado.used_at = ahora
    repo.mark_used(creado)
    assert repo.get_valid(user.id, "hash123", ahora) is None


def test_token_blacklist_repository(db_session):
    repo = SqlAlchemyTokenBlacklistRepositoryMP(db_session)
    assert repo.exists("abc") is False
    repo.add("abc")
    assert repo.exists("abc") is True