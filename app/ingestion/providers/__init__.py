from app.ingestion.providers.amex import AmexScraper
from app.ingestion.providers.mastercard import MastercardScraper
from app.ingestion.providers.unionpay import UnionPayScraper
from app.ingestion.providers.visa import VisaScraper

SCRAPER_REGISTRY = {
    "mastercard": MastercardScraper,
    "visa": VisaScraper,
    "amex": AmexScraper,
    "unionpay": UnionPayScraper,
}
