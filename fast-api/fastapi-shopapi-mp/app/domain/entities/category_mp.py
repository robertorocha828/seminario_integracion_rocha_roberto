# app/domain/entities/category.py
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Category:
    """Tema mp: una Category es un área académica
    (ej. name="Tecnologías de la Información", slug="tecnologias-de-la-informacion")."""

    id: int | None
    name: str
    slug: str
    description: str = ""
    is_active: bool = True
    created_at: datetime | None = None