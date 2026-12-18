from __future__ import annotations

import math
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from typing import List

import typer

from .database import DEFAULT_DB_PATH, init_db
from .service import ShowManagerService

app = typer.Typer(help="Database initializer for Show Manager.")


def _fake_io_fetch(batch: int, run_id: int) -> list[dict]:
    """Simulate I/O-bound work (e.g., remote fetch) with a small sleep."""
    time.sleep(0.1)
    return [
        {
            "title": f"Threaded Show {run_id}-{batch}-{i}",
            "genre": "drama" if i % 2 == 0 else "comedy",
            "duration": 60 + i * 5,
            "rating": 5.0 + i * 0.3,
        }
        for i in range(3)
    ]


def _load_threaded_shows(batches: int, run_id: int) -> list[dict]:
    """Multithreaded I/O-bound loader."""
    results: list[dict] = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for chunk in pool.map(lambda b: _fake_io_fetch(b, run_id), range(1, batches + 1)):
            results.extend(chunk)
    return results


def _build_show(index: int, run_id: int) -> dict:
    # Simulate CPU-bound math for ratings/durations
    duration = 90 + int(math.sqrt(index) * 5) % 60
    rating = round((math.sin(index) + 1) * 4 + 2, 1)
    return {
        "title": f"Generated Show {run_id}-{index}",
        "genre": "sci-fi" if index % 2 == 0 else "drama",
        "duration": duration,
        "rating": max(0.0, min(10.0, rating)),
    }


def _build_show_with_run(args: tuple[int, int]) -> dict:
    idx, run_id = args
    return _build_show(idx, run_id)


def _generate_dummy_shows(amount: int, run_id: int) -> List[dict]:
    with ProcessPoolExecutor() as pool:
        return list(pool.map(_build_show_with_run, ((idx, run_id) for idx in range(1, amount + 1))))


def initialize_database(generated_shows: int = 25) -> Path:
    """Generate data with multiprocessing (CPU) and multithreading (I/O) and load into SQLite."""
    init_db()
    service = ShowManagerService()
    run_id = int(time.time())

    # CPU-bound: generate synthetic shows in processes
    generated = _generate_dummy_shows(generated_shows, run_id)
    # I/O-bound: simulate threaded fetch/load for extra shows
    threaded_shows = _load_threaded_shows(batches=5, run_id=run_id)

    service.bulk_create_shows(generated)
    service.bulk_create_shows(threaded_shows)
    return DEFAULT_DB_PATH


@app.command("init-db")
def init_db_command(
    generated_shows: int = typer.Option(25, help="How many synthetic shows to generate."),
):
    db_path = initialize_database(generated_shows)
    typer.echo(f"Database initialized at {db_path}")


@app.callback(invoke_without_command=True)
def main_command(
    generated_shows: int = typer.Option(
        25,
        help="How many synthetic shows to generate. If no subcommand is given, this runs init-db.",
    ),
):
    """If no subcommand is provided, run the default init-db flow."""
    # When invoked without a subcommand, run init logic directly.
    if typer.get_app_dir("show-manager"):
        pass  # noop to silence unused import warning
    db_path = initialize_database(generated_shows)
    typer.echo(f"Database initialized at {db_path}")


def main():
    app()
