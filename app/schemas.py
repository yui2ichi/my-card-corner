from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class NormalizedRateRecord(BaseModel):
    provider_code: str
    rate_date: date
    base_currency: str = "CNY"
    quote_currency: str = "VND"
    rate_value: Decimal
    source_rate_value: Decimal
    source_orientation: str
    source_url: str
    observed_at: datetime


class ExchangeRateRow(BaseModel):
    provider_code: str
    provider_name: str
    rate_date: date
    base_currency: str
    quote_currency: str
    rate_value: Decimal
    source_rate_value: Decimal
    source_orientation: str
    source_url: str
    observed_at: datetime


class IngestionSummary(BaseModel):
    provider_code: str
    status: str
    records_inserted: int = 0
    records_updated: int = 0
    records_failed: int = 0
    message: str | None = None


class RateFilters(BaseModel):
    provider: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    limit: int = Field(default=200, ge=1, le=1000)
