from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.web.routes_rates import router as rates_router

settings = get_settings()
app = FastAPI(title=settings.app_name)
app.include_router(rates_router)
app.mount("/static", StaticFiles(directory=Path("app/web/static")), name="static")


@app.get("/")
def root():
    return {"message": f"{settings.app_name} is running", "rates_page": "/rates"}
