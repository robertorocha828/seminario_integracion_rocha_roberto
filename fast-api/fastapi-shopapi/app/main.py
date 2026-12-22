# app/presentation/main.py
import app
from app.presentation.api.routers import auth, categories, debug, health
# ...
app.include_router(categories.router, prefix="/api")