# app/presentation/api/routers/health.py
from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health/")
def health_check() -> dict[str, str]:
    """Endpoint de salud — de la API de Admisiones para Centro educativos."""
    return {"status": "ok", "version": "1.0"}