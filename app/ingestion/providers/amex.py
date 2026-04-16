from __future__ import annotations

from datetime import date

from app.ingestion.base import ProviderScraper


class AmexScraper(ProviderScraper):
    provider_code = "amex"
    provider_name = "American Express"

    def fetch_rate(self, rate_date: date):
        raise NotImplementedError(
            "American Express does not expose a stable public by-date quote endpoint in this MVP. Add a supported integration before enabling this provider."
        )
