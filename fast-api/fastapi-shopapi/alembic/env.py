from alembic import context

from app.infrastructure.config import settings
from app.infrastructure.db.database import Base
from app.infrastructure.db import models  # noqa: F401

config = context.config

target_metadata = Base.metadata

config.set_main_option("sqlalchemy.url", settings.database_url)