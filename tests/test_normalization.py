from datetime import date
from decimal import Decimal

from app.services.normalization import normalize_rate


def test_normalize_vnd_per_cny_keeps_value():
    record = normalize_rate(
        provider_code="mastercard",
        rate_date=date(2026, 4, 10),
        source_rate_value=Decimal("3860.6871906"),
        source_orientation="VND_PER_CNY",
        source_url="https://example.com",
    )

    assert record.rate_value == Decimal("3860.6871906000")


def test_normalize_cny_per_vnd_inverts_value():
    record = normalize_rate(
        provider_code="demo",
        rate_date=date(2026, 4, 10),
        source_rate_value=Decimal("0.00025"),
        source_orientation="CNY_PER_VND",
        source_url="https://example.com",
    )

    assert record.rate_value == Decimal("4000.0000000000")
