"""Extra tests beyond the original Udacity suite."""

import pytest

import tournament
from tournament import (
    countPlayers,
    pair_standings,
    playerStandings,
    registerPlayer,
    reportMatch,
    swissPairings,
)


def test_pair_standings_pairs_adjacent_players():
    standings = [(1, "A", 2, 2), (2, "B", 1, 2), (3, "C", 1, 2), (4, "D", 0, 2)]
    assert pair_standings(standings) == [(1, "A", 2, "B"), (3, "C", 4, "D")]


def test_pair_standings_empty():
    assert pair_standings([]) == []


def test_database_url_reads_environment(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://user@example/db")
    assert tournament.database_url() == "postgresql://user@example/db"


def test_database_url_default(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert tournament.database_url() == tournament.DEFAULT_DATABASE_URL


def test_connect_failure_raises_connection_error(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://nobody@127.0.0.1:1/none?connect_timeout=2")
    with pytest.raises(ConnectionError):
        tournament.connect()


@pytest.mark.usefixtures("db")
def test_names_are_stored_verbatim():
    """Names go through query parameters, so quotes and SQL are just text."""
    names = ["Boots O'Neal", "Robert'); DROP TABLE players;--"]
    for name in names:
        registerPlayer(name)
    assert countPlayers() == 2
    assert sorted(row[1] for row in playerStandings()) == sorted(names)


@pytest.mark.usefixtures("db")
def test_standings_sorted_by_wins():
    for name in ["P1", "P2", "P3", "P4"]:
        registerPlayer(name)
    ids = [row[0] for row in playerStandings()]
    reportMatch(ids[3], ids[0])
    reportMatch(ids[3], ids[1])
    reportMatch(ids[2], ids[1])
    standings = playerStandings()
    assert [row[2] for row in standings] == [2, 1, 0, 0]
    assert standings[0][0] == ids[3]
    assert {row[0]: row[3] for row in standings} == {
        ids[0]: 1,
        ids[1]: 2,
        ids[2]: 1,
        ids[3]: 2,
    }


@pytest.mark.usefixtures("db")
def test_second_round_pairs_winners_and_losers():
    for name in ["A", "B", "C", "D"]:
        registerPlayer(name)
    ids = [row[0] for row in playerStandings()]
    reportMatch(ids[0], ids[1])
    reportMatch(ids[2], ids[3])
    pairs = {frozenset([p[0], p[2]]) for p in swissPairings()}
    assert pairs == {frozenset([ids[0], ids[2]]), frozenset([ids[1], ids[3]])}
