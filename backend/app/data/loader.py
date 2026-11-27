"""Dataset loader with automatic synthetic generation fallback, validation, and caching."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import json
import pandas as pd

from app.config import (
    MATCHES_PROCESSED_PATH,
    MATCHES_RAW_PATH,
    PLAYERS_PROCESSED_PATH,
    PLAYERS_RAW_PATH,
    PROCESSED_DATA_DIR,
    RAW_DATA_DIR,
    TEAMS_PROCESSED_PATH,
    TEAMS_RAW_PATH,
)
from app.data.preprocessor import preprocess_players, preprocess_teams
from app.data.validator import (
    ValidationReport,
    validate_matches_df,
    validate_players_df,
    validate_teams_df,
)
from data_generator import write_raw_datasets


@dataclass
class DatasetBundle:
    players: pd.DataFrame
    teams: pd.DataFrame
    matches: pd.DataFrame
    player_report: ValidationReport
    team_report: ValidationReport
    match_report: ValidationReport


def build_and_save_processed(force_regenerate_raw: bool = False) -> DatasetBundle:
    """Load raw CSVs (generating if missing), validate, preprocess, and persist processed CSVs."""
    if force_regenerate_raw or not (
        PLAYERS_RAW_PATH.exists() and TEAMS_RAW_PATH.exists() and MATCHES_RAW_PATH.exists()
    ):
        write_raw_datasets(RAW_DATA_DIR)

    raw_players = pd.read_csv(PLAYERS_RAW_PATH)
    raw_teams = pd.read_csv(TEAMS_RAW_PATH)
    raw_matches = pd.read_csv(MATCHES_RAW_PATH)

    clean_players, p_rep = validate_players_df(raw_players)
    clean_teams, t_rep = validate_teams_df(raw_teams)
    clean_matches, m_rep = validate_matches_df(raw_matches)

    proc_players = preprocess_players(clean_players)
    proc_teams = preprocess_teams(clean_teams)
    proc_matches = clean_matches.copy()

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    proc_players.to_csv(PLAYERS_PROCESSED_PATH, index=False)
    proc_teams.to_csv(TEAMS_PROCESSED_PATH, index=False)
    proc_matches.to_csv(MATCHES_PROCESSED_PATH, index=False)

    metadata = {
        "is_synthetic": True,
        "seed": 42,
        "players_rows": len(proc_players),
        "unique_players": int(proc_players["player_id"].nunique()),
        "teams_rows": len(proc_teams),
        "unique_teams": int(proc_teams["team"].nunique()),
        "matches_rows": len(proc_matches),
        "seasons": sorted(proc_players["season"].unique().tolist()),
        "competitions": sorted(proc_players["competition"].unique().tolist()),
        "validation_warnings": p_rep.warnings,
    }
    (PROCESSED_DATA_DIR / "metadata.json").write_text(json.dumps(metadata, indent=2))

    return DatasetBundle(
        players=proc_players,
        teams=proc_teams,
        matches=proc_matches,
        player_report=p_rep,
        team_report=t_rep,
        match_report=m_rep,
    )


@lru_cache(maxsize=1)
def get_datasets() -> DatasetBundle:
    """Cached singleton dataset bundle for API and analytics services."""
    return build_and_save_processed(force_regenerate_raw=False)


# Alias used by API routes and main.py
get_dataset_bundle = get_datasets
