"""Data validation layer: checks schema, types, ranges, duplicates, and denominators."""
from __future__ import annotations

from dataclasses import dataclass, field
import pandas as pd

from app.config import (
    MATCH_REQUIRED_COLUMNS,
    PLAYER_REQUIRED_COLUMNS,
    TEAM_REQUIRED_COLUMNS,
    VALID_POSITIONS,
)

# Aliases used throughout this module
REQUIRED_PLAYER_COLUMNS = PLAYER_REQUIRED_COLUMNS
REQUIRED_TEAM_COLUMNS = TEAM_REQUIRED_COLUMNS
REQUIRED_MATCH_COLUMNS = MATCH_REQUIRED_COLUMNS


class DataValidationError(ValueError):
    """Raised when dataset fails critical structural or integrity checks."""


@dataclass
class ValidationReport:
    valid: bool
    row_count: int
    duplicates_removed: int = 0
    invalid_rows_dropped: int = 0
    output_rows: int = 0
    warnings: list[str] = field(default_factory=list)


def validate_and_clean_players(df: pd.DataFrame) -> tuple[pd.DataFrame, ValidationReport]:
    """Alias kept for backward compatibility with tests."""
    if df is None or df.empty:
        return pd.DataFrame(), ValidationReport(valid=True, row_count=0, output_rows=0)
    return validate_players_df(df)


def validate_players_df(df: pd.DataFrame) -> tuple[pd.DataFrame, ValidationReport]:
    """Validate and sanitize player-season DataFrame, returning clean df and report."""
    if df is None or df.empty:
        raise DataValidationError("Player dataset is empty.")

    missing_cols = [c for c in REQUIRED_PLAYER_COLUMNS if c not in df.columns]
    if missing_cols:
        raise DataValidationError(f"Missing required player columns: {', '.join(missing_cols)}")

    cleaned = df.copy()
    warnings: list[str] = []

    # Add team_id if missing (derived from team name)
    if "team_id" not in cleaned.columns:
        teams = sorted(cleaned["team"].unique())
        team_map = {t: f"T{i+1:03d}" for i, t in enumerate(teams)}
        cleaned["team_id"] = cleaned["team"].map(team_map)

    # Remove duplicate (player_id, season, team) keeping first occurrence
    before_dup = len(cleaned)
    cleaned = cleaned.drop_duplicates(subset=["player_id", "season", "team"], keep="first")
    dup_removed = before_dup - len(cleaned)
    if dup_removed > 0:
        warnings.append(f"Removed {dup_removed} duplicate player-season records.")

    # Normalize position strings and drop unknown positions
    cleaned["position"] = cleaned["position"].astype(str).str.strip().str.upper()
    bad_pos_mask = ~cleaned["position"].isin(VALID_POSITIONS)
    invalid_pos = int(bad_pos_mask.sum())
    if invalid_pos > 0:
        cleaned = cleaned[~bad_pos_mask]
        warnings.append(f"Dropped {invalid_pos} rows with unsupported positions.")

    # Coerce numeric columns safely and clip non-negative counts
    non_neg_cols = [
        "age", "matches_played", "starts", "minutes_played", "goals", "assists",
        "shots", "shots_on_target", "xg", "xa", "key_passes",
        "passes_completed", "passes_attempted", "progressive_passes",
        "progressive_passes_completed", "long_passes", "crosses",
        "tackles", "tackles_won", "interceptions", "recoveries", "blocks",
        "clearances", "aerial_duels", "aerial_duels_won",
        "saves", "shots_faced", "clean_sheets", "goals_conceded",
        "yellow_cards", "red_cards", "rating",
    ]
    for col in non_neg_cols:
        cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce").fillna(0)
        cleaned[col] = cleaned[col].clip(lower=0)

    # Logical bounds enforcement
    cleaned["shots_on_target"] = cleaned[["shots_on_target", "shots"]].min(axis=1)
    cleaned["passes_completed"] = cleaned[["passes_completed", "passes_attempted"]].min(axis=1)
    cleaned["progressive_passes_completed"] = cleaned[
        ["progressive_passes_completed", "progressive_passes"]
    ].min(axis=1)
    cleaned["tackles_won"] = cleaned[["tackles_won", "tackles"]].min(axis=1)
    cleaned["aerial_duels_won"] = cleaned[["aerial_duels_won", "aerial_duels"]].min(axis=1)
    cleaned["starts"] = cleaned[["starts", "matches_played"]].min(axis=1)
    cleaned["rating"] = cleaned["rating"].clip(lower=1.0, upper=10.0)

    zero_min_count = int((cleaned["minutes_played"] <= 0).sum())
    if zero_min_count > 0:
        warnings.append(f"{zero_min_count} rows have 0 minutes_played; per-90 rates guarded to 0.0.")

    if cleaned.empty:
        raise DataValidationError("No valid player rows remain after validation.")

    return cleaned.reset_index(drop=True), ValidationReport(
        valid=True,
        row_count=len(cleaned),
        duplicates_removed=dup_removed,
        invalid_rows_dropped=invalid_pos,
        output_rows=len(cleaned),
        warnings=warnings,
    )


def validate_teams_df(df: pd.DataFrame) -> tuple[pd.DataFrame, ValidationReport]:
    if df is None or df.empty:
        raise DataValidationError("Team dataset is empty.")
    missing_cols = [c for c in REQUIRED_TEAM_COLUMNS if c not in df.columns]
    if missing_cols:
        raise DataValidationError(f"Missing required team columns: {', '.join(missing_cols)}")
    cleaned = df.drop_duplicates(subset=["team", "season", "competition"], keep="first").reset_index(drop=True)
    return cleaned, ValidationReport(valid=True, row_count=len(cleaned))


def validate_matches_df(df: pd.DataFrame) -> tuple[pd.DataFrame, ValidationReport]:
    if df is None or df.empty:
        raise DataValidationError("Match dataset is empty.")
    missing_cols = [c for c in REQUIRED_MATCH_COLUMNS if c not in df.columns]
    if missing_cols:
        raise DataValidationError(f"Missing required match columns: {', '.join(missing_cols)}")
    cleaned = df.drop_duplicates(subset=["match_id"], keep="first").reset_index(drop=True)
    return cleaned, ValidationReport(valid=True, row_count=len(cleaned))
