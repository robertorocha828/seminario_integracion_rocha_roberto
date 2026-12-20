# app/presentation/api/schemas/user.py
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AspiranteOut(BaseModel):
    id: int
    username: str
    email: str
    first_name: str
    last_name: str
    is_staff: bool
    is_active: bool
    date_joined: datetime

    model_config = ConfigDict(from_attributes=True)