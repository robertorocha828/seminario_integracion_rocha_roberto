# tests/test_ports.py
from app.domain.entities.category import Category
from app.domain.repositories.category_repository import CategoryFilters, CategoryRepository
from app.domain.services.password_reset_tokens import (
    decode_uid,
    encode_uid,
    generate_reset_token,
    hash_token,
)
from app.domain.services.slugifier import slugify
from app.domain.value_objects import Page


def test_slugify_normaliza_acentos_y_espacios():
    assert slugify("Electrónica y Más") == "electronica-y-mas"


def test_encode_decode_uid_roundtrip():
    uid = encode_uid(42)
    assert decode_uid(uid) == 42


def test_decode_uid_invalido_devuelve_none():
    assert decode_uid("!!!no-es-base64!!!") is None


def test_generate_reset_token_hash_es_determinista():
    token_plano, token_hash = generate_reset_token()
    assert hash_token(token_plano) == token_hash


class _InMemoryCategoryRepository(CategoryRepository):
    """Implementación falsa — demuestra que cualquier adaptador que cumpla
    el puerto es intercambiable (DIP/LSP), sin tocar SQLAlchemy ni casos de uso."""

    def __init__(self) -> None:
        self._items: dict[int, Category] = {}
        self._next_id = 1

    def get_by_id(self, category_id):
        return self._items.get(category_id)

    def exists_by_name(self, name, exclude_id=None):
        return any(c.name == name and c.id != exclude_id for c in self._items.values())

    def exists_by_slug(self, slug, exclude_id=None):
        return any(c.slug == slug and c.id != exclude_id for c in self._items.values())

    def add(self, category):
        category.id = self._next_id
        self._items[category.id] = category
        self._next_id += 1
        return category

    def update(self, category):
        self._items[category.id] = category
        return category

    def delete(self, category):
        del self._items[category.id]

    def list(self, filters: CategoryFilters, page, page_size):
        items = list(self._items.values())
        return Page(items=items, total=len(items), page=page, page_size=page_size)

    def list_all(self):
        return list(self._items.values())


def test_fake_repository_satisface_el_puerto():
    repo: CategoryRepository = _InMemoryCategoryRepository()
    creada = repo.add(Category(id=None, name="Electrónica", slug="electronica"))
    assert creada.id == 1
    assert repo.exists_by_name("Electrónica") is True
    assert repo.get_by_id(1) is creada