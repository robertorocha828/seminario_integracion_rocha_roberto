# app/domain/entities/user.py
from dataclasses import dataclass
from datetime import datetime


@dataclass
class User:
    """Entidad de dominio. No sabe nada de SQLAlchemy, Pydantic ni de dónde
    se sirven los archivos de media — eso es un detalle de infraestructura
    (ver `app/presentation/api/mappers.py`), no una regla de negocio.

    Tema mp: un User es un aspirante o personal de admisiones
    (ej. username="roberto.rocha").
    """

    id: int | None
    username: str
    email: str
    hashed_password: str
    first_name: str = ""
    last_name: str = ""
    is_staff: bool = False
    is_active: bool = True
    date_joined: datetime | None = None
    avatar: str | None = None