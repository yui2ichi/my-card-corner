from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from httpx import Client

from app.schemas import NormalizedRateRecord


class ProviderScraper(ABC):
    provider_code: str
    provider_name: str

    def __init__(self, client: Client):
        self.client = client

    @abstractmethod
    def fetch_rate(self, rate_date: date) -> NormalizedRateRecord:
        raise NotImplementedError
