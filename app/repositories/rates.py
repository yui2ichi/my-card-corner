from __future__ import annotations

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.models import ExchangeRate, IngestionRun, Provider, utcnow
from app.schemas import ExchangeRateRow, NormalizedRateRecord, RateFilters

PROVIDER_SEED = {
    "mastercard": "Mastercard",
    "visa": "Visa",
    "amex": "American Express",
    "unionpay": "UnionPay",
}


def ensure_providers(session: Session) -> None:
    existing_codes = {
        code for code, in session.execute(select(Provider.code))
    }
    for code, name in PROVIDER_SEED.items():
        if code not in existing_codes:
            session.add(Provider(code=code, name=name, is_active=True))
    session.commit()


def get_provider_by_code(session: Session, code: str) -> Provider:
    provider = session.scalar(select(Provider).where(Provider.code == code))
    if provider is None:
        raise ValueError(f"Unknown provider: {code}")
    return provider


def start_ingestion_run(session: Session, provider: Provider) -> IngestionRun:
    run = IngestionRun(provider_id=provider.id, status="running")
    session.add(run)
    session.commit()
    session.refresh(run)
    return run


def finish_ingestion_run(
    session: Session,
    run: IngestionRun,
    *,
    status: str,
    inserted: int,
    updated: int,
    failed: int,
    error_summary: str | None = None,
) -> IngestionRun:
    run.status = status
    run.records_inserted = inserted
    run.records_updated = updated
    run.records_failed = failed
    run.error_summary = error_summary
    run.finished_at = utcnow()
    session.add(run)
    session.commit()
    session.refresh(run)
    return run


def upsert_exchange_rate(session: Session, provider: Provider, record: NormalizedRateRecord) -> tuple[ExchangeRate, bool]:
    existing = session.scalar(
        select(ExchangeRate).where(
            ExchangeRate.provider_id == provider.id,
            ExchangeRate.rate_date == record.rate_date,
            ExchangeRate.base_currency == record.base_currency,
            ExchangeRate.quote_currency == record.quote_currency,
        )
    )
    created = existing is None
    exchange_rate = existing or ExchangeRate(
        provider_id=provider.id,
        rate_date=record.rate_date,
        base_currency=record.base_currency,
        quote_currency=record.quote_currency,
    )
    exchange_rate.rate_value = record.rate_value
    exchange_rate.source_rate_value = record.source_rate_value
    exchange_rate.source_orientation = record.source_orientation
    exchange_rate.source_url = record.source_url
    exchange_rate.observed_at = record.observed_at
    session.add(exchange_rate)
    session.commit()
    session.refresh(exchange_rate)
    return exchange_rate, created


def query_rates(session: Session, filters: RateFilters) -> list[ExchangeRateRow]:
    stmt: Select[tuple[ExchangeRate, Provider]] = (
        select(ExchangeRate, Provider)
        .join(Provider, Provider.id == ExchangeRate.provider_id)
        .order_by(ExchangeRate.rate_date.desc(), Provider.code.asc())
        .limit(filters.limit)
    )
    if filters.provider:
        stmt = stmt.where(Provider.code == filters.provider)
    if filters.start_date:
        stmt = stmt.where(ExchangeRate.rate_date >= filters.start_date)
    if filters.end_date:
        stmt = stmt.where(ExchangeRate.rate_date <= filters.end_date)

    rows = session.execute(stmt).all()
    return [
        ExchangeRateRow(
            provider_code=provider.code,
            provider_name=provider.name,
            rate_date=exchange_rate.rate_date,
            base_currency=exchange_rate.base_currency,
            quote_currency=exchange_rate.quote_currency,
            rate_value=exchange_rate.rate_value,
            source_rate_value=exchange_rate.source_rate_value,
            source_orientation=exchange_rate.source_orientation,
            source_url=exchange_rate.source_url,
            observed_at=exchange_rate.observed_at,
        )
        for exchange_rate, provider in rows
    ]
