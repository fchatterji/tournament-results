# tournament-results

Swiss-system tournament planner (Udacity 2016 project). Python 3.12, psycopg 3, PostgreSQL 17 via docker compose, uv, pytest, ruff.

## Commands
- Install: `uv sync`
- Database: `docker compose up -d` (Postgres on localhost:5432, user/password/db `tournament`; loads `tournament.sql` on first start)
- Test: `uv run pytest` (reloads `tournament.sql`, wiping the DB at `DATABASE_URL`; DB tests skip if Postgres is down, fail on CI)
- Lint / format: `uv run ruff check .` and `uv run ruff format .`
- No app server or build step: `tournament.py` is a library.

## Architecture
- `tournament.py`: `connect()` opens a psycopg connection from `DATABASE_URL` (default matches docker compose) and raises `ConnectionError` on failure. `execute()` / `fetch_all()` wrap a `with connect()` block (commit + close). The public functions (`registerPlayer`, `reportMatch`, `playerStandings`, `swissPairings`, ...) are one query each. `pair_standings()` is the pure pairing logic used by `swissPairings()`.
- `tournament.sql`: idempotent schema (drops and recreates). Tables `players`, `matches`; views `v_wins` / `v_losses` -> `v_players_wins` / `v_players_losses` -> `v_standings` (sorted by wins desc, then id).
- `conftest.py`: session fixture `schema` loads `tournament.sql`; fixture `db` clears players and matches before each DB test.
- Tests: `tournament_test.py` (original Udacity checks, pytest form) and `test_tournament_extra.py`.
- CI: `.github/workflows/ci.yml`, Postgres service container, `uv sync --locked`, ruff, pytest. Triggers on the `master` branch.

## Conventions
- Keep the camelCase public function names: they are the Udacity API the tests use. New helpers use snake_case.
- SQL only with `%s` query parameters, never string formatting.
- ruff config in `pyproject.toml` (line length 100). Formatting changes go in their own commit.

## Rules
- Don't change the behaviour checked by `tournament_test.py`.
- Never commit `.env`; keep `.env.example` in sync with config.
- Keep the Udacity notice in README.
- Public repo. Commit on `master` (the default branch) and push; no force-push.
