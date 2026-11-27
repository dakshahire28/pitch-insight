"""Data preprocessing and enrichment: computes per-90 rates, efficiency, and team metrics."""
from __future__ import annotations

import numpy as np
import pandas as pd


def safe_div_series(num: pd.Series, den: pd.Series, scale: float = 1.0) -> pd.Series:
    """Divide num by den safely, returning 0.0 where denominator <= 0."""
    valid = den > 0
    out = pd.Series(0.0, index=num.index, dtype=float)
    out.loc[valid] = (num.loc[valid].astype(float) / den.loc[valid].astype(float)) * scale
    return out


def safe_series_div(numerator: pd.Series, denominator: pd.Series, scale: float = 1.0, default: float = 0.0) -> pd.Series:
    """Safely divide two numeric series, guarding against zero, NaN, and negative denominators."""
    num = pd.to_numeric(numerator, errors="coerce").fillna(0.0)
    den = pd.to_numeric(denominator, errors="coerce").fillna(0.0)
    result = np.where(den > 0, (num / np.where(den > 0, den, 1.0)) * scale, default)
    return pd.Series(result, index=numerator.index, dtype=float)


def preprocess_players(df: pd.DataFrame) -> pd.DataFrame:
    """Enrich validated player-season DataFrame with football rate & efficiency metrics."""
    out = df.copy()
    mins = out["minutes_played"]

    # Totals & composites
    out["goal_contributions"] = out["goals"] + out["assists"]
    out["defensive_actions"] = (
        out["tackles"] + out["interceptions"] + out["blocks"] + out["clearances"]
    )

    # Per-90 metrics (safe against zero minutes)
    out["goals_p90"] = safe_div_series(out["goals"], mins, 90.0).round(2)
    out["assists_p90"] = safe_div_series(out["assists"], mins, 90.0).round(2)
    out["goal_contributions_p90"] = safe_div_series(out["goal_contributions"], mins, 90.0).round(2)
    out["shots_p90"] = safe_div_series(out["shots"], mins, 90.0).round(2)
    out["xg_p90"] = safe_div_series(out["xg"], mins, 90.0).round(2)
    out["xa_p90"] = safe_div_series(out["xa"], mins, 90.0).round(2)
    out["key_passes_p90"] = safe_div_series(out["key_passes"], mins, 90.0).round(2)
    out["chance_creation_p90"] = safe_div_series(
        out["key_passes"] + out["assists"], mins, 90.0
    ).round(2)
    out["progressive_passes_p90"] = safe_div_series(out["progressive_passes"], mins, 90.0).round(2)
    out["defensive_actions_p90"] = safe_div_series(out["defensive_actions"], mins, 90.0).round(2)
    out["tackles_p90"] = safe_div_series(out["tackles"], mins, 90.0).round(2)
    out["interceptions_p90"] = safe_div_series(out["interceptions"], mins, 90.0).round(2)
    out["recoveries_p90"] = safe_div_series(out["recoveries"], mins, 90.0).round(2)
    out["goals_conceded_p90"] = np.where(
        out["position"] == "GK",
        safe_div_series(out["goals_conceded"], mins, 90.0).round(2),
        0.0,
    )

    # Efficiency & accuracy percentages
    out["goals_minus_xg"] = (out["goals"] - out["xg"]).round(2)
    out["assists_minus_xa"] = (out["assists"] - out["xa"]).round(2)
    out["shooting_accuracy"] = safe_div_series(out["shots_on_target"], out["shots"], 100.0).round(1)
    out["shot_conversion"] = safe_div_series(out["goals"], out["shots"], 100.0).round(1)
    out["pass_accuracy"] = safe_div_series(
        out["passes_completed"], out["passes_attempted"], 100.0
    ).round(1)
    out["progressive_pass_accuracy"] = safe_div_series(
        out["progressive_passes_completed"], out["progressive_passes"], 100.0
    ).round(1)
    out["tackle_success_rate"] = safe_div_series(out["tackles_won"], out["tackles"], 100.0).round(1)
    out["aerial_success_rate"] = safe_div_series(
        out["aerial_duels_won"], out["aerial_duels"], 100.0
    ).round(1)
    out["save_percentage"] = np.where(
        out["position"] == "GK",
        safe_div_series(out["saves"], out["shots_faced"], 100.0).round(1),
        0.0,
    )
    return out


def preprocess_teams(df: pd.DataFrame) -> pd.DataFrame:
    """Enrich validated team-season DataFrame with match-rate & efficiency metrics."""
    out = df.copy()
    mp = out["matches_played"]
    out["win_pct"] = safe_div_series(out["wins"], mp, 100.0).round(1)
    out["goals_per_match"] = safe_div_series(out["goals_scored"], mp, 1.0).round(2)
    out["goals_conceded_per_match"] = safe_div_series(out["goals_conceded"], mp, 1.0).round(2)
    out["points_per_match"] = safe_div_series(out["points"], mp, 1.0).round(2)
    out["xg_diff"] = (out["xg_for"] - out["xg_against"]).round(2)
    out["attack_efficiency"] = safe_div_series(out["goals_scored"], out["xg_for"], 1.0).round(2)
    out["defensive_performance"] = safe_div_series(out["xg_against"], out["goals_conceded"], 1.0).round(2)
    return out
