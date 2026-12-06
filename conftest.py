"""Shared pytest fixtures: a Postgres database with a fresh tournament schema."""

import os
from pathlib import Path

import psycopg
import pytest

import tournament

SCHEMA = Path(__file__).with_name("tournament.sql")


@pytest.fixture(scope="session")
def schema():
    """Load tournament.sql once per test run (drops and recreates all tables).

    Skips the database tests when Postgres is unreachable, except on CI
    (CI=true), where a missing database is a failure.
    """
    try:
        connection = psycopg.connect(tournament.database_url(), connect_timeout=5)
    except psycopg.OperationalError as error:
        if os.environ.get("CI"):
            raise
        pytest.skip(f"Postgres not reachable at DATABASE_URL ({error.__class__.__name__})")
    with connection:
        connection.execute(SCHEMA.read_text(encoding="utf-8"))


@pytest.fixture
def db(schema):
    """Start each database test with no players and no matches."""
    tournament.deleteMatches()
    tournament.deletePlayers()
