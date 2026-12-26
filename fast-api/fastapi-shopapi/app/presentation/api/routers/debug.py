# app/presentation/api/routers/debug.py
from datetime import datetime, timezone

from fastapi import APIRouter

from app.presentation.api.schemas.users import UserOut

router = APIRouter(tags=["debug"])


@router.get("/_debug/users-sample/", response_model=UserOut)
def users_sample() -> UserOut:
    return UserOut(
        id=999,
        username="usuario_demo",
        email="demo@shopapi.test",
        first_name="Demo",
        last_name="ShopAPI",
        is_staff=False,
        is_active=True,
        date_joined=datetime.now(timezone.utc),
    )