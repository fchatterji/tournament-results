-- Table definitions for the tournament project.
--
-- Run this against an existing database (docker compose creates one called
-- "tournament" and loads this file on first start). It drops and recreates
-- the tables and views, so running it again resets all data.

DROP VIEW IF EXISTS v_standings, v_players_losses, v_losses, v_players_wins, v_wins;
DROP TABLE IF EXISTS matches, players;

-- one table for players, with id and name
CREATE TABLE players (
    id serial PRIMARY KEY,
    name text
);

-- one table for matches, with id, player win (fk), player lose (fk)
CREATE TABLE matches (
    id serial PRIMARY KEY,
    winner_id int REFERENCES players(id),
    loser_id int REFERENCES players(id)
);

CREATE VIEW v_wins AS
        SELECT winner_id, count(*) AS wins
        FROM matches
        GROUP BY winner_id;

CREATE VIEW v_players_wins AS
        SELECT id, name, COALESCE(wins, 0) AS wins
        FROM players LEFT JOIN v_wins
        ON players.id = v_wins.winner_id;

CREATE VIEW v_losses AS
        SELECT loser_id, count(*) AS losses
        FROM matches
        GROUP BY loser_id;

CREATE VIEW v_players_losses AS
        SELECT id, name, COALESCE(losses, 0) AS losses
        FROM players LEFT JOIN v_losses
        ON players.id = v_losses.loser_id;

-- ties on wins are broken by id so standings and pairings are deterministic
CREATE VIEW v_standings AS
        SELECT v_players_wins.id, v_players_wins.name, wins, wins + losses AS matches
        FROM v_players_wins LEFT JOIN v_players_losses
        ON v_players_wins.id = v_players_losses.id
        ORDER BY wins DESC, v_players_wins.id;
