from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.infrastructure.config_mp import settings
from app.presentation.api.error_handlers_mp import register_exception_handlers
from app.presentation.api.routers import auth_mp, categories_mp, debug_mp, health_mp

app = FastAPI(
    title="ShopAPI (FastAPI edition)",
    description=(
        "Reconstrucción contrato-compatible de ShopAPI, originalmente "
        "construida con Django + DRF. Consumida por apps React Native, "
        "Flutter y Kotlin sin modificaciones del lado del cliente. "
        "Implementada con Clean Architecture (Uncle Bob): domain → "
        "application → infrastructure/presentation, con la regla de "
        "dependencia apuntando siempre hacia adentro."
    ),
    version="1.0.0",
    contact={"name": "Admisiones", "email": "soporte@admisiones.dev"},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(health_mp.router, prefix="/api")
app.include_router(debug_mp.router, prefix="/api")
app.include_router(auth_mp.router, prefix="/api")
app.include_router(categories_mp.router, prefix="/api")

settings.MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
app.mount(settings.MEDIA_URL, StaticFiles(directory=settings.MEDIA_ROOT), name="media")