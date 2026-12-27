# app/presentation/api/schemas/users.py (archivo completo de esta página)
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class UserProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    first_name: str
    last_name: str
    is_staff: bool
    is_active: bool
    date_joined: datetime
    num_orders: int
    avatar_url: str | None = None


class UserProfileUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    email: EmailStr | None = None


class ChangePasswordIn(BaseModel):
    current_password: str
    new_password: str
    new_password2: str


class UserAdminOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    first_name: str
    last_name: str
    is_staff: bool
    is_active: bool
    date_joined: datetime
    num_orders: int
    avatar_url: str | None = None


class UserAdminCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    first_name: str = ""
    last_name: str = ""
    is_staff: bool = False
    is_active: bool = True


class UserAdminUpdate(BaseModel):
    email: EmailStr | None = None
    first_name: str | None = None
    last_name: str | None = None
    is_staff: bool | None = None
    is_active: bool | None = None


class UserAdminPut(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str
    is_staff: bool
    is_active: bool


class UserStatsOut(BaseModel):
    total: int
    active: int
    inactive: int
    staff: int

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    first_name: str
    last_name: str
    is_staff: bool
    is_active: bool
    date_joined: datetime