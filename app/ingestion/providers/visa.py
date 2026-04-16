from __future__ import annotations

from datetime import date

from app.ingestion.base import ProviderScraper


class VisaScraper(ProviderScraper):
    provider_code = "visa"
    provider_name = "Visa"

    def fetch_rate(self, rate_date: date):
        raise NotImplementedError(
            "Visa's public consumer calculator is bot-protected. Wire this provider to Visa's authenticated Foreign Exchange API when credentials are available."
        )
