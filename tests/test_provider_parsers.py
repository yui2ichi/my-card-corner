from datetime import date
from decimal import Decimal

from httpx import Client, MockTransport, Request, Response

from app.ingestion.providers.mastercard import MastercardScraper
from app.ingestion.providers.unionpay import UnionPayScraper



def test_mastercard_scraper_parses_conversion_rate():
    def handler(request: Request) -> Response:
        assert request.url.params["transaction_currency"] == "CNY"
        assert request.url.params["cardholder_billing_currency"] == "VND"
        return Response(200, json={"data": {"conversionRate": "3860.6871906"}})

    client = Client(transport=MockTransport(handler), base_url="https://example.com")
    scraper = MastercardScraper(client)

    record = scraper.fetch_rate(date(2026, 4, 10))

    assert record.rate_value == Decimal("3860.6871906000")
    assert record.provider_code == "mastercard"



def test_unionpay_scraper_parses_daily_file():
    def handler(request: Request) -> Response:
        assert request.url.path.endswith("/20260410.json")
        return Response(
            200,
            json={
                "exchangeRateJson": [
                    {"transCur": "USD", "baseCur": "VND", "rateData": 25000},
                    {"transCur": "CNY", "baseCur": "VND", "rateData": 3600.5},
                ]
            },
        )

    client = Client(transport=MockTransport(handler), base_url="https://example.com")
    scraper = UnionPayScraper(client)

    record = scraper.fetch_rate(date(2026, 4, 10))

    assert record.rate_value == Decimal("3600.5000000000")
    assert record.provider_code == "unionpay"
