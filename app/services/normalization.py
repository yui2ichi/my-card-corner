from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_HALF_UP

from app.schemas import NormalizedRateRecord

RATE_SCALE = Decimal("0.0000000001")


def quantize_rate(value: Decimal) -> Decimal:
    return value.quantize(RATE_SCALE, rounding=ROUND_HALF_UP)


def normalize_rate(
    *,
    provider_code: str,
    rate_date: date,
    source_rate_value: Decimal,
    source_orientation: str,
    source_url: str,
    observed_at: datetime | None = None,
) -> NormalizedRateRecord:
    if observed_at is None:
        observed_at = datetime.now(timezone.utc)
    if observed_at.tzinfo is None:
        observed_at = observed_at.replace(tzinfo=timezone.utc)

    if source_rate_value <= 0:
        raise ValueError("source_rate_value must be positive")

    if source_orientation == "CNY_PER_VND":
        rate_value = Decimal("1") / source_rate_value
    elif source_orientation == "VND_PER_CNY":
        rate_value = source_rate_value
    else:
        raise ValueError(f"Unsupported source orientation: {source_orientation}")

    return NormalizedRateRecord(
        provider_code=provider_code,
        rate_date=rate_date,
        base_currency="CNY",
        quote_currency="VND",
        rate_value=quantize_rate(rate_value),
        source_rate_value=quantize_rate(source_rate_value),
        source_orientation=source_orientation,
        source_url=source_url,
        observed_at=observed_at,
    )
