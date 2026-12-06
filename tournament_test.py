#
# Test cases for tournament.py
# These tests are not exhaustive, but they should cover the majority of cases.
#
# Converted from the original Udacity print-based script to pytest. The checks
# are the same; the numbered messages became test names and assertion messages.

import pytest

from tournament import (
    countPlayers,
    deleteMatches,
    deletePlayers,
    playerStandings,
    registerPlayer,
    reportMatch,
    swissPairings,
)

pytestmark = pytest.mark.usefixtures("db")


def testCount():
    """
    Test for initial player count,
             player count after 1 and 2 players registered,
             player count after players deleted.
    """
    deleteMatches()
    deletePlayers()
    c = countPlayers()
    assert c != "0", "countPlayers should return numeric zero, not string '0'."
    assert c == 0, "After deletion, countPlayers should return zero."
    registerPlayer("Chandra Nalaar")
    c = countPlayers()
    assert c == 1, f"After one player registers, countPlayers() should be 1. Got {c}"
    registerPlayer("Jace Beleren")
    c = countPlayers()
    assert c == 2, f"After two players register, countPlayers() should be 2. Got {c}"
    deletePlayers()
    c = countPlayers()
    assert c == 0, "After deletion, countPlayers should return zero."


def testStandingsBeforeMatches():
    """
    Test to ensure players are properly represented in standings prior
    to any matches being reported.
    """
    deleteMatches()
    deletePlayers()
    registerPlayer("Melpomene Murray")
    registerPlayer("Randy Schwartz")
    standings = playerStandings()
    assert len(standings) >= 2, (
        "Players should appear in playerStandings even before they have played any matches."
    )
    assert len(standings) <= 2, "Only registered players should appear in standings."
    assert len(standings[0]) == 4, "Each playerStandings row should have four columns."
    [(id1, name1, wins1, matches1), (id2, name2, wins2, matches2)] = standings
    assert matches1 == 0 and matches2 == 0 and wins1 == 0 and wins2 == 0, (
        "Newly registered players should have no matches or wins."
    )
    assert {name1, name2} == {"Melpomene Murray", "Randy Schwartz"}, (
        "Registered players' names should appear in standings, "
        "even if they have no matches played."
    )


def testReportMatches():
    """
    Test that matches are reported properly.
    Test to confirm matches are deleted properly.
    """
    deleteMatches()
    deletePlayers()
    registerPlayer("Bruno Walton")
    registerPlayer("Boots O'Neal")
    registerPlayer("Cathy Burton")
    registerPlayer("Diane Grant")
    standings = playerStandings()
    [id1, id2, id3, id4] = [row[0] for row in standings]
    reportMatch(id1, id2)
    reportMatch(id3, id4)
    standings = playerStandings()
    for i, _n, w, m in standings:
        assert m == 1, "Each player should have one match recorded."
        if i in (id1, id3):
            assert w == 1, "Each match winner should have one win recorded."
        elif i in (id2, id4):
            assert w == 0, "Each match loser should have zero wins recorded."
    deleteMatches()
    standings = playerStandings()
    assert len(standings) == 4, "Match deletion should not change number of players in standings."
    for _i, _n, w, m in standings:
        assert m == 0, "After deleting matches, players should have zero matches recorded."
        assert w == 0, "After deleting matches, players should have zero wins recorded."


def testPairings():
    """
    Test that pairings are generated properly both before and after match reporting.
    """
    deleteMatches()
    deletePlayers()
    registerPlayer("Twilight Sparkle")
    registerPlayer("Fluttershy")
    registerPlayer("Applejack")
    registerPlayer("Pinkie Pie")
    registerPlayer("Rarity")
    registerPlayer("Rainbow Dash")
    registerPlayer("Princess Celestia")
    registerPlayer("Princess Luna")
    standings = playerStandings()
    [id1, id2, id3, id4, id5, id6, id7, id8] = [row[0] for row in standings]
    pairings = swissPairings()
    assert len(pairings) == 4, (
        f"For eight players, swissPairings should return 4 pairs. Got {len(pairings)}"
    )

    reportMatch(id1, id2)
    reportMatch(id3, id4)
    reportMatch(id5, id6)
    reportMatch(id7, id8)
    pairings = swissPairings()
    assert len(pairings) == 4, (
        f"For eight players, swissPairings should return 4 pairs. Got {len(pairings)}"
    )
    possible_pairs = {
        frozenset([id1, id3]),
        frozenset([id1, id5]),
        frozenset([id1, id7]),
        frozenset([id3, id5]),
        frozenset([id3, id7]),
        frozenset([id5, id7]),
        frozenset([id2, id4]),
        frozenset([id2, id6]),
        frozenset([id2, id8]),
        frozenset([id4, id6]),
        frozenset([id4, id8]),
        frozenset([id6, id8]),
    }
    actual_pairs = {frozenset([pid1, pid2]) for pid1, _n1, pid2, _n2 in pairings}
    for pair in actual_pairs:
        assert pair in possible_pairs, "After one match, players with one win should be paired."
