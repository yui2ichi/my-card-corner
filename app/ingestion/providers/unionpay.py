from __future__ import annotations

from datetime import date
from decimal import Decimal

from app.ingestion.base import ProviderScraper
from app.services.normalization import normalize_rate


class UnionPayScraper(ProviderScraper):
    provider_code = "unionpay"
    provider_name = "UnionPay"
    source_url_template = "https://www.unionpayintl.com/upload/jfimg/{date_key}.json"

    def fetch_rate(self, rate_date: date):
        date_key = rate_date.strftime("%Y%m%d")
        url = self.source_url_template.format(date_key=date_key)
        response = self.client.get(url)
        response.raise_for_status()
        payload = response.json()["exchangeRateJson"]
        match = next(
            (
                row for row in payload
                if row["transCur"] == "CNY" and row["baseCur"] == "VND"
            ),
            None,
        )
        if match is None:
            raise ValueError(f"UnionPay did not return CNY/VND for {rate_date.isoformat()}")

        return normalize_rate(
            provider_code=self.provider_code,
            rate_date=rate_date,
            source_rate_value=Decimal(str(match["rateData"])),
            source_orientation="VND_PER_CNY",
            source_url=url,
        )
