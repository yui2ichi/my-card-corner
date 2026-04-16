from __future__ import annotations

from datetime import date, timedelta

import typer

from app.config import get_settings
from app.db import SessionLocal
from app.ingestion.orchestrator import IngestionOrchestrator

cli = typer.Typer(help="Exchange rate ingestion commands")


def parse_iso_date(value: str | None) -> date | None:
    if value is None:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise typer.BadParameter("Date must use YYYY-MM-DD format") from exc


@cli.command("run")
def run(provider: str, for_date: str | None = None) -> None:
    target_date = parse_iso_date(for_date) or date.today()
    with SessionLocal() as session:
        orchestrator = IngestionOrchestrator(session)
        try:
            summary = orchestrator.ingest_provider_for_date(provider, target_date)
            typer.echo(summary.model_dump_json(indent=2))
        finally:
            orchestrator.close()


@cli.command("run-all")
def run_all(for_date: str | None = None) -> None:
    target_date = parse_iso_date(for_date) or date.today()
    with SessionLocal() as session:
        orchestrator = IngestionOrchestrator(session)
        try:
            summaries = orchestrator.ingest_all_for_date(target_date)
            for summary in summaries:
                typer.echo(summary.model_dump_json(indent=2))
        finally:
            orchestrator.close()


@cli.command("backfill")
def backfill(provider: str, days: int | None = None) -> None:
    settings = get_settings()
    total_days = days or settings.default_backfill_days
    end_date = date.today()
    start_date = end_date - timedelta(days=total_days - 1)
    with SessionLocal() as session:
        orchestrator = IngestionOrchestrator(session)
        try:
            summaries = orchestrator.ingest_provider_range(provider, start_date, end_date)
            for summary in summaries:
                typer.echo(summary.model_dump_json(indent=2))
        finally:
            orchestrator.close()


if __name__ == "__main__":
    cli()
