# app/presentation/api/routers/debug_mp.py
# Autor: Roberto Rocha - Admisiones del Instituto Central Técnico
from datetime import datetime, timezone

from fastapi import APIRouter

from app.presentation.api.schemas.user_mp import AspiranteOut

router = APIRouter(tags=["debug"])


@router.get("/_debug/aspirantes-sample/", response_model=AspiranteOut)
def aspirantes_sample() -> AspiranteOut:
    return AspiranteOut(
        id=999,
        username="roberto_rocha",
        email="roberto.rocha@ute.edu.ec",
        first_name="Roberto",
        last_name="Rocha",
        is_staff=False,
        is_active=True,
        date_joined=datetime.now(timezone.utc),
    )
