from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db import get_db
from app.repositories.rates import query_rates
from app.schemas import RateFilters

router = APIRouter()
templates = Jinja2Templates(directory="app/web/templates")


@router.get("/api/rates")
def api_rates(
    provider: str | None = None,
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    limit: int = Query(default=200, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    filters = RateFilters(provider=provider, start_date=start_date, end_date=end_date, limit=limit)
    return [row.model_dump(mode="json") for row in query_rates(db, filters)]


@router.get("/rates", response_class=HTMLResponse)
def rates_page(
    request: Request,
    provider: str | None = None,
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    limit: int = Query(default=200, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    filters = RateFilters(provider=provider, start_date=start_date, end_date=end_date, limit=limit)
    rows = query_rates(db, filters)
    return templates.TemplateResponse(
        request,
        "rates/index.html",
        {
            "rows": rows,
            "filters": filters,
        },
    )
