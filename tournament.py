#!/usr/bin/env python
#
# tournament.py -- implementation of a Swiss-system tournament
#

import os

import psycopg

DEFAULT_DATABASE_URL = "postgresql://tournament:tournament@localhost:5432/tournament"


def database_url():
    """Return the connection string from DATABASE_URL, or the local default."""
    return os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)


def connect():
    """Connect to the PostgreSQL database.  Returns a database connection."""
    try:
        return psycopg.connect(database_url())
    except psycopg.OperationalError as error:
        raise ConnectionError(
            "Failure to connect to the database. Is Postgres running and "
            "DATABASE_URL set? (see .env.example)"
        ) from error


def execute(query, params=None):
    """Run a statement that changes data and commit it."""
    with connect() as connection:
        connection.execute(query, params)


def fetch_all(query, params=None):
    """Run a query and return all rows."""
    with connect() as connection:
        return connection.execute(query, params).fetchall()


def deleteMatches():
    """Remove all the match records from the database."""
    execute("DELETE FROM matches;")


def deletePlayers():
    """Remove all the player records from the database."""
    execute("DELETE FROM players;")


def countPlayers():
    """Returns the number of players currently registered."""
    return fetch_all("SELECT count(*) FROM players;")[0][0]


def registerPlayer(name):
    """Add a player to the tournament database.

    The database assigns a unique serial id number for the player.  (This
    should be handled by your SQL database schema, not in your Python code.)

    Args:
      name: the player's full name (need not be unique).
    """
    execute("INSERT INTO players (name) VALUES (%s);", (name,))


def playerStandings():
    """Return a list of the players and their win records, sorted by wins.

    The first entry in the list should be the player in first place, or a
    player tied for first place if there is currently a tie.

    Returns:
      A list of tuples, each of which contains (id, name, wins, matches):
        id: the player's unique id (assigned by the database)
        name: the player's full name (as registered)
        wins: the number of matches the player has won
        matches: the number of matches the player has played
    """
    return fetch_all("SELECT id, name, wins, matches FROM v_standings;")


def reportMatch(winner, loser):
    """Record the outcome of a single match between two players.

    Args:
      winner:  the id number of the player who won
      loser:  the id number of the player who lost
    """
    execute(
        "INSERT INTO matches (winner_id, loser_id) VALUES (%s, %s);",
        (winner, loser),
    )


def pair_standings(standings):
    """Pair adjacent players from a standings list.

    Takes (id, name, wins, matches) rows already sorted by wins and returns
    (id1, name1, id2, name2) tuples: first with second, third with fourth, ...
    """
    players = [(standing[0], standing[1]) for standing in standings]
    evens = players[0::2]
    odds = players[1::2]
    return [first + second for first, second in zip(evens, odds, strict=False)]


def swissPairings():
    """Return a list of pairs of players for the next round of a match.

    Assuming that there are an even number of players registered, each player
    appears exactly once in the pairings.  Each player is paired with another
    player with an equal or nearly-equal win record, that is, a player adjacent
    to him or her in the standings.

    Returns:
      A list of tuples, each of which contains (id1, name1, id2, name2)
        id1: the first player's unique id
        name1: the first player's name
        id2: the second player's unique id
        name2: the second player's name
    """
    return pair_standings(playerStandings())
