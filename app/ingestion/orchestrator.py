from __future__ import annotations

from datetime import date, timedelta

import httpx
from sqlalchemy.orm import Session

from app.config import get_settings
from app.ingestion.providers import SCRAPER_REGISTRY
from app.repositories.rates import ensure_providers, finish_ingestion_run, get_provider_by_code, start_ingestion_run, upsert_exchange_rate
from app.schemas import IngestionSummary


class IngestionOrchestrator:
    def __init__(self, session: Session):
        self.session = session
        settings = get_settings()
        self.client = httpx.Client(
            timeout=settings.request_timeout_seconds,
            headers={"User-Agent": "my-little-corner/0.1"},
            follow_redirects=True,
        )
        ensure_providers(self.session)

    def close(self) -> None:
        self.client.close()

    def ingest_provider_for_date(self, provider_code: str, rate_date: date) -> IngestionSummary:
        provider = get_provider_by_code(self.session, provider_code)
        run = start_ingestion_run(self.session, provider)
        scraper_cls = SCRAPER_REGISTRY[provider_code]
        scraper = scraper_cls(self.client)

        try:
            record = scraper.fetch_rate(rate_date)
            _, created = upsert_exchange_rate(self.session, provider, record)
            inserted = 1 if created else 0
            updated = 0 if created else 1
            finish_ingestion_run(
                self.session,
                run,
                status="success",
                inserted=inserted,
                updated=updated,
                failed=0,
            )
            return IngestionSummary(
                provider_code=provider_code,
                status="success",
                records_inserted=inserted,
                records_updated=updated,
            )
        except Exception as exc:
            finish_ingestion_run(
                self.session,
                run,
                status="failed",
                inserted=0,
                updated=0,
                failed=1,
                error_summary=str(exc),
            )
            return IngestionSummary(
                provider_code=provider_code,
                status="failed",
                records_failed=1,
                message=str(exc),
            )

    def ingest_provider_range(self, provider_code: str, start_date: date, end_date: date) -> list[IngestionSummary]:
        summaries: list[IngestionSummary] = []
        current = start_date
        while current <= end_date:
            summaries.append(self.ingest_provider_for_date(provider_code, current))
            current += timedelta(days=1)
        return summaries

    def ingest_all_for_date(self, rate_date: date) -> list[IngestionSummary]:
        return [
            self.ingest_provider_for_date(provider_code, rate_date)
            for provider_code in SCRAPER_REGISTRY
        ]
