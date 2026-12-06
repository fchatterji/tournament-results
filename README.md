# tournament-results

A Swiss-system tournament planner: a PostgreSQL database stores players and matches, and a Python module reports standings and pairs players for the next round.

## Status
Done. Udacity Full Stack Nanodegree project from 2016, ported to Python 3.12 and psycopg 3 in 2026; it runs against a local docker Postgres instead of the original Vagrant VM.

## Quick start
```powershell
uv sync                    # installs Python 3.12 deps into .venv
docker compose up -d       # Postgres on localhost:5432, database "tournament", schema loaded
uv run pytest              # runs the test suite against that database
```
The connection string comes from `DATABASE_URL` (see `.env.example`). The default in `tournament.py` already matches the docker database, so you only need to set it for another server:
```powershell
$env:DATABASE_URL = "postgresql://user:password@host:5432/tournament"
```

## Usage
`tournament.py` is a library; use it from Python:
```powershell
uv run python -c "import tournament as t; t.registerPlayer('Ada'); t.registerPlayer('Bob'); print(t.swissPairings())"
```
Functions (names kept from the Udacity API):
- `registerPlayer(name)`, `countPlayers()`, `deletePlayers()`
- `reportMatch(winner_id, loser_id)`, `deleteMatches()`
- `playerStandings()` -> `[(id, name, wins, matches), ...]` sorted by wins (ties by id)
- `swissPairings()` -> `[(id1, name1, id2, name2), ...]` pairing adjacent players in the standings

Reset the schema (drops all data):
```powershell
docker compose exec db psql -U tournament -d tournament -f /docker-entrypoint-initdb.d/tournament.sql
```

## Project structure
```
tournament.py             Swiss tournament functions (psycopg 3, DATABASE_URL)
tournament.sql            schema: players, matches tables and standings views (idempotent)
tournament_test.py        original Udacity tests, converted to pytest
test_tournament_extra.py  extra tests (pairing logic, config, parameterized SQL, ordering)
conftest.py               loads tournament.sql once per run; skips DB tests if Postgres is down
docker-compose.yml        local Postgres 17 that loads tournament.sql on first start
.github/workflows/ci.yml  lint + tests against a Postgres service container
```

## Development
```powershell
uv run pytest              # all tests
uv run ruff check .        # lint
uv run ruff format .       # format
```
The test run reloads `tournament.sql`, which wipes the database it points at. Database tests are skipped locally when Postgres is unreachable; on CI (`CI=true`) that is a failure. Pure-Python tests (pairing, config, connection errors) always run.

## Notes
- What was broken in the 2016 version: Python 2 only (`print` statements), psycopg2 with a hardcoded `dbname=tournament`, a bare `except` that swallowed connection errors and then crashed on unpacking `None`, a schema file that only worked inside `psql` (`DROP DATABASE` + `\c`), and a Vagrant VM from the Udacity course as the only way to run it.
- `tournament.sql` no longer creates the database; docker compose (`POSTGRES_DB`) or `createdb tournament` does that.
- Standings now break ties by player id so pairings are deterministic.
- All SQL uses query parameters; player names are never formatted into SQL.

### Copyright
This project is part of the Udacity Full Stack Web Developer Nanodegree (https://www.udacity.com/course/full-stack-web-developer-nanodegree--nd004). The test cases and function stubs come from the Udacity course material. The rest is released under the MIT license (see `LICENSE`).
