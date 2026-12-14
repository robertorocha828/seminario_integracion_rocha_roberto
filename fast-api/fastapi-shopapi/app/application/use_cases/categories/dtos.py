# app/application/use_cases/categories/dtos.py
from dataclasses import dataclass

from app.domain.entities.category import Category


@dataclass
class CategoryView:
    """Una categoría junto con su contador de productos activos — ese
    contador no es un campo de la entidad, se deriva de otro agregado."""

    category: Category
    total_products: int