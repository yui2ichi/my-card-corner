# My Little Corner

A Python website and scraper project for collecting and browsing **CNY -> VND** exchange rates by date from:
- Mastercard
- Visa
- American Express
- UnionPay

Rates are stored in **Postgres** and exposed through a **FastAPI** website and JSON API.

## Current status

Implemented:
- FastAPI website with HTML table view
- JSON API for querying stored rates
- Postgres schema with Alembic migration
- CLI ingestion commands
- Working scrapers for:
  - Mastercard
  - UnionPay
- Placeholder adapters for:
  - Visa
  - American Express
- Automated tests

Notes:
- Visa public calculator pages are bot-protected, so the current adapter is intentionally unsupported until an authenticated Visa API is added.
- American Express does not yet have a stable public by-date scraper in this MVP, so the current adapter is also intentionally unsupported.
- Local Postgres is configured on **port 5433** because port 5432 was already in use.

## Project structure

```text
my-little-corner/
├── alembic/
├── app/
│   ├── ingestion/
│   │   ├── providers/
│   │   ├── base.py
│   │   ├── cli.py
│   │   └── orchestrator.py
│   ├── repositories/
│   ├── services/
│   ├── web/
│   ├── config.py
│   ├── db.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
├── tests/
├── .env.example
├── alembic.ini
├── docker-compose.yml
└── pyproject.toml
```

## Requirements

- Python 3.10+
- Docker + Docker Compose

## Setup

### 1. Create virtual environment and install dependencies

```bash
python3 -m venv .venv
.venv/bin/pip install -e .[dev]
```

### 2. Create local environment file

```bash
cp .env.example .env
```

### 3. Start Postgres

```bash
docker compose up -d
```

### 4. Run database migrations

```bash
.venv/bin/alembic upgrade head
```

## Run the website

```bash
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8008
```

Then open:
- Website: `http://127.0.0.1:8008/rates`
- API: `http://127.0.0.1:8008/api/rates`

## Ingestion commands

### Ingest one provider for one date

```bash
.venv/bin/python -m app.ingestion.cli run mastercard --for-date 2026-04-10
.venv/bin/python -m app.ingestion.cli run unionpay --for-date 2026-04-10
```

### Ingest all providers for one date

```bash
.venv/bin/python -m app.ingestion.cli run-all --for-date 2026-04-10
```

### Backfill recent days for one provider

```bash
.venv/bin/python -m app.ingestion.cli backfill mastercard --days 30
.venv/bin/python -m app.ingestion.cli backfill unionpay --days 30
```

## Supported providers

### Mastercard
Implemented using Mastercard's public conversion endpoint.

Stored rate format:
- canonical value: `1 CNY = X VND`

### UnionPay
Implemented using UnionPay's public daily JSON rate files.

Stored rate format:
- canonical value: `1 CNY = X VND`

### Visa
Not enabled in this MVP.

Reason:
- public consumer calculator is bot-protected
- should be replaced with Visa's authenticated Foreign Exchange API

### American Express
Not enabled in this MVP.

Reason:
- no stable public by-date quote endpoint was wired for this version

## Database tables

### `providers`
Stores provider metadata.

### `exchange_rates`
Stores normalized exchange-rate rows:
- provider
- rate date
- base currency
- quote currency
- normalized rate value
- source rate value
- source orientation
- source URL
- observed timestamp

### `ingestion_runs`
Stores scrape run history:
- provider
- started/finished timestamps
- status
- inserted/updated/failed counters
- error summary

## Filters

The website and API support:
- `provider`
- `start_date`
- `end_date`
- `limit`

Example:

```bash
curl "http://127.0.0.1:8008/api/rates?provider=mastercard&start_date=2026-04-01&end_date=2026-04-15"
```

## Testing

Run tests with:

```bash
.venv/bin/pytest tests
```

## Example verified data

Verified sample rows were ingested for `2026-04-10`:
- Mastercard: `3860.6871906000`
- UnionPay: `3873.0056327000`

## Next improvements

Possible next steps:
- add charts to the website
- integrate Visa authenticated API
- add a supported American Express integration
- add cron/systemd automation for daily scraping
- add pagination and better UI filtering
