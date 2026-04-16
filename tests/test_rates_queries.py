from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db import Base
from app.models import ExchangeRate, Provider
from app.repositories.rates import query_rates
from app.schemas import RateFilters



def test_query_rates_filters_by_provider_and_date():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, class_=Session)

    with SessionLocal() as session:
        mastercard = Provider(code="mastercard", name="Mastercard", is_active=True)
        unionpay = Provider(code="unionpay", name="UnionPay", is_active=True)
        session.add_all([mastercard, unionpay])
        session.commit()

        session.add_all(
            [
                ExchangeRate(
                    provider_id=mastercard.id,
                    rate_date=date(2026, 4, 10),
                    base_currency="CNY",
                    quote_currency="VND",
                    rate_value=Decimal("3860.1"),
                    source_rate_value=Decimal("3860.1"),
                    source_orientation="VND_PER_CNY",
                    source_url="https://example.com/mc",
                    observed_at=datetime.now(timezone.utc),
                ),
                ExchangeRate(
                    provider_id=unionpay.id,
                    rate_date=date(2026, 4, 11),
                    base_currency="CNY",
                    quote_currency="VND",
                    rate_value=Decimal("3600.5"),
                    source_rate_value=Decimal("3600.5"),
                    source_orientation="VND_PER_CNY",
                    source_url="https://example.com/up",
                    observed_at=datetime.now(timezone.utc),
                ),
            ]
        )
        session.commit()

        rows = query_rates(
            session,
            RateFilters(provider="unionpay", start_date=date(2026, 4, 11), end_date=date(2026, 4, 11), limit=50),
        )

        assert len(rows) == 1
        assert rows[0].provider_code == "unionpay"
        assert rows[0].rate_date == date(2026, 4, 11)
