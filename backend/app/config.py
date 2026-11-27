"""Application constants, data paths, valid columns, and thresholds."""
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = ROOT_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

PLAYERS_RAW_PATH = RAW_DATA_DIR / "players.csv"
TEAMS_RAW_PATH = RAW_DATA_DIR / "teams.csv"
MATCHES_RAW_PATH = RAW_DATA_DIR / "matches.csv"

PLAYERS_PROCESSED_PATH = PROCESSED_DATA_DIR / "players_enriched.csv"
TEAMS_PROCESSED_PATH = PROCESSED_DATA_DIR / "teams_enriched.csv"
MATCHES_PROCESSED_PATH = PROCESSED_DATA_DIR / "matches_enriched.csv"

VALID_POSITIONS = ["GK", "DEF", "MID", "FWD"]
DEFAULT_MIN_ELIGIBLE_MINUTES = 450
AWARDS_MIN_MINUTES = 900

PLAYER_REQUIRED_COLUMNS = [
    "player_id", "player_name", "team", "competition", "season",
    "position", "age", "nationality", "matches_played", "starts",
    "minutes_played", "goals", "assists", "shots", "shots_on_target",
    "xg", "xa", "passes_completed", "passes_attempted", "key_passes",
    "progressive_passes", "progressive_passes_completed", "long_passes", "crosses",
    "tackles", "tackles_won", "interceptions", "recoveries", "blocks",
    "clearances", "aerial_duels", "aerial_duels_won",
    "saves", "shots_faced", "clean_sheets", "goals_conceded",
    "yellow_cards", "red_cards", "rating",
]

TEAM_REQUIRED_COLUMNS = [
    "team_id", "team", "competition", "season", "matches_played",
    "wins", "draws", "losses", "points", "goals_scored", "goals_conceded",
    "goal_difference", "clean_sheets", "xg_for", "xg_against", "possession_avg",
]

MATCH_REQUIRED_COLUMNS = [
    "match_id", "date", "competition", "season",
    "home_team", "away_team",
    "home_goals", "away_goals", "home_xg", "away_xg",
    "home_shots", "away_shots", "home_possession", "away_possession",
]

POSITION_COLORS = {
    "GK": "#facc15",
    "DEF": "#60a5fa",
    "MID": "#2dd4bf",
    "FWD": "#00ff85",
}
