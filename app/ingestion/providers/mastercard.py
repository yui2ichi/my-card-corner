from __future__ import annotations

from datetime import date
from decimal import Decimal

from app.ingestion.base import ProviderScraper
from app.services.normalization import normalize_rate


class MastercardScraper(ProviderScraper):
    provider_code = "mastercard"
    provider_name = "Mastercard"
    source_url = "https://www.mastercard.com/marketingservices/public/mccom-services/currency-conversions/conversion-rates"

    def fetch_rate(self, rate_date: date):
        response = self.client.get(
            self.source_url,
            params={
                "exchange_date": rate_date.isoformat(),
                "transaction_currency": "CNY",
                "cardholder_billing_currency": "VND",
                "bank_fee": "0",
                "transaction_amount": "1",
            },
        )
        response.raise_for_status()
        payload = response.json()["data"]
        return normalize_rate(
            provider_code=self.provider_code,
            rate_date=rate_date,
            source_rate_value=Decimal(str(payload["conversionRate"])),
            source_orientation="VND_PER_CNY",
            source_url=str(response.url),
        )
