"""Core football KPI, aggregation, and rate metric calculations."""
import numpy as np
import pandas as pd

import numpy as np

def safe_series_div(numerator, denominator, scale: float = 1.0, default: float = 0.0):
    num = pd.to_numeric(numerator, errors="coerce").fillna(0.0)
    den = pd.to_numeric(denominator, errors="coerce").fillna(0.0)
    result = np.where(den > 0, (num / np.where(den > 0, den, 1.0)) * scale, default)
    return pd.Series(result, index=numerator.index, dtype=float)


def safe_div(num: float, den: float, scale: float = 1.0, default: float = 0.0) -> float:
    if den is None or pd.isna(den) or den <= 0:
        return default
    if num is None or pd.isna(num):
        return default
    return float((num / den) * scale)


def compute_overview_kpis(players_df: pd.DataFrame, teams_df: pd.DataFrame, matches_df: pd.DataFrame) -> dict:
    if players_df.empty:
        return {
            "total_players": 0,
            "total_teams": 0,
            "total_matches": 0,
            "total_goals": 0,
            "total_assists": 0,
            "total_minutes": 0,
            "avg_rating": 0.0,
            "avg_goals_per_match": 0.0,
            "total_xg": 0.0,
            "top_scorer": None,
            "top_assister": None,
        }

    total_players = int(players_df["player_id"].nunique())
    total_teams = int(players_df["team"].nunique())
    total_matches = int(len(matches_df)) if not matches_df.empty else int(teams_df["matches_played"].sum() // 2)
    total_goals = int(players_df["goals"].sum())
    total_assists = int(players_df["assists"].sum())
    total_minutes = int(players_df["minutes_played"].sum())
    avg_rating = round(float(players_df["rating"].mean()), 2)
    total_xg = round(float(players_df["xg"].sum()), 1)

    match_goals = int(matches_df["home_goals"].sum() + matches_df["away_goals"].sum()) if not matches_df.empty else total_goals
    avg_gpm = round(safe_div(match_goals, total_matches), 2)

    agg = aggregate_players(players_df)
    top_sc_row = agg.sort_values(["goals", "goal_contributions", "minutes_played"], ascending=False).iloc[0]
    top_as_row = agg.sort_values(["assists", "goal_contributions", "minutes_played"], ascending=False).iloc[0]

    return {
        "total_players": total_players,
        "total_teams": total_teams,
        "total_matches": total_matches,
        "total_goals": total_goals,
        "total_assists": total_assists,
        "total_minutes": total_minutes,
        "avg_rating": avg_rating,
        "avg_goals_per_match": avg_gpm,
        "total_xg": total_xg,
        "top_scorer": {
            "player_id": int(top_sc_row["player_id"]),
            "player_name": str(top_sc_row["player_name"]),
            "team": str(top_sc_row["team"]),
            "goals": int(top_sc_row["goals"]),
        },
        "top_assister": {
            "player_id": int(top_as_row["player_id"]),
            "player_name": str(top_as_row["player_name"]),
            "team": str(top_as_row["team"]),
            "assists": int(top_as_row["assists"]),
        },
    }


def aggregate_players(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate multi-season player records cleanly, recalculating rates from summed numerators/denominators."""
    if df.empty:
        return df.copy()

    ordered = df.sort_values("season")
    sum_cols = [
        "matches_played", "starts", "minutes_played", "goals", "assists",
        "shots", "shots_on_target", "xg", "xa", "passes_completed", "passes_attempted",
        "key_passes", "progressive_passes", "progressive_passes_completed",
        "long_passes", "crosses", "tackles", "tackles_won", "interceptions",
        "recoveries", "blocks", "clearances", "aerial_duels", "aerial_duels_won",
        "saves", "shots_faced", "clean_sheets", "goals_conceded",
        "yellow_cards", "red_cards",
    ]
    agg_spec: dict = {
        "player_name": ("player_name", "last"),
        "team": ("team", "last"),
        "team_id": ("team_id", "last"),
        "competition": ("competition", "last"),
        "position": ("position", "last"),
        "nationality": ("nationality", "last"),
        "age": ("age", "max"),
        "seasons_count": ("season", "nunique"),
        "season": ("season", lambda s: ", ".join(sorted(s.unique()))),
        "rating": ("rating", "mean"),
    }
    for c in sum_cols:
        agg_spec[c] = (c, "sum")

    agg = ordered.groupby("player_id", as_index=False).agg(**agg_spec)
    agg["rating"] = agg["rating"].round(2)

    mins90 = agg["minutes_played"] / 90.0
    agg["goal_contributions"] = agg["goals"] + agg["assists"]
    agg["defensive_actions"] = agg["tackles"] + agg["interceptions"] + agg["blocks"] + agg["clearances"]

    agg["goals_p90"] = safe_series_div(agg["goals"], mins90).round(2)
    agg["assists_p90"] = safe_series_div(agg["assists"], mins90).round(2)
    agg["goal_contributions_p90"] = safe_series_div(agg["goal_contributions"], mins90).round(2)
    agg["shots_p90"] = safe_series_div(agg["shots"], mins90).round(2)
    agg["xg_p90"] = safe_series_div(agg["xg"], mins90).round(2)
    agg["xa_p90"] = safe_series_div(agg["xa"], mins90).round(2)
    agg["key_passes_p90"] = safe_series_div(agg["key_passes"], mins90).round(2)
    agg["chance_creation_p90"] = safe_series_div(agg["key_passes"] + agg["assists"], mins90).round(2)
    agg["progressive_passes_p90"] = safe_series_div(agg["progressive_passes"], mins90).round(2)
    agg["defensive_actions_p90"] = safe_series_div(agg["defensive_actions"], mins90).round(2)
    agg["tackles_p90"] = safe_series_div(agg["tackles"], mins90).round(2)
    agg["interceptions_p90"] = safe_series_div(agg["interceptions"], mins90).round(2)
    agg["recoveries_p90"] = safe_series_div(agg["recoveries"], mins90).round(2)
    agg["saves_p90"] = safe_series_div(agg["saves"], mins90).round(2)
    agg["goals_conceded_p90"] = safe_series_div(agg["goals_conceded"], mins90).round(2)

    agg["shooting_accuracy"] = safe_series_div(agg["shots_on_target"], agg["shots"], scale=100.0).round(1)
    agg["shot_conversion"] = safe_series_div(agg["goals"], agg["shots"], scale=100.0).round(1)
    agg["goals_minus_xg"] = (agg["goals"] - agg["xg"]).round(2)
    agg["pass_accuracy"] = safe_series_div(agg["passes_completed"], agg["passes_attempted"], scale=100.0).round(1)
    agg["progressive_pass_accuracy"] = safe_series_div(
        agg["progressive_passes_completed"], agg["progressive_passes"], scale=100.0
    ).round(1)
    agg["tackle_success_rate"] = safe_series_div(agg["tackles_won"], agg["tackles"], scale=100.0).round(1)
    agg["aerial_success_rate"] = safe_series_div(agg["aerial_duels_won"], agg["aerial_duels"], scale=100.0).round(1)
    agg["save_percentage"] = safe_series_div(agg["saves"], agg["shots_faced"], scale=100.0).round(1)
    return agg


def aggregate_teams(players_df: pd.DataFrame, teams_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate team performance across filtered seasons with player contribution totals."""
    if teams_df.empty and players_df.empty:
        return pd.DataFrame()

    t_agg = (
        teams_df.sort_values("season")
        .groupby(["team_id", "team", "competition"], as_index=False)
        .agg(
            matches_played=("matches_played", "sum"),
            wins=("wins", "sum"),
            draws=("draws", "sum"),
            losses=("losses", "sum"),
            points=("points", "sum"),
            goals_scored=("goals_scored", "sum"),
            goals_conceded=("goals_conceded", "sum"),
            goal_difference=("goal_difference", "sum"),
            clean_sheets=("clean_sheets", "sum"),
            xg_for=("xg_for", "sum"),
            xg_against=("xg_against", "sum"),
            possession_avg=("possession_avg", "mean"),
        )
    )

    t_agg["win_pct"] = safe_series_div(t_agg["wins"], t_agg["matches_played"], scale=100.0).round(1)
    t_agg["goals_per_match"] = safe_series_div(t_agg["goals_scored"], t_agg["matches_played"]).round(2)
    t_agg["goals_conceded_per_match"] = safe_series_div(t_agg["goals_conceded"], t_agg["matches_played"]).round(2)
    t_agg["xg_diff"] = (t_agg["xg_for"] - t_agg["xg_against"]).round(2)
    t_agg["attack_efficiency"] = safe_series_div(t_agg["goals_scored"], t_agg["xg_for"]).round(2)
    t_agg["defensive_overperformance"] = (t_agg["xg_against"] - t_agg["goals_conceded"]).round(2)
    t_agg["possession_avg"] = t_agg["possession_avg"].round(1)
    t_agg["xg_for"] = t_agg["xg_for"].round(2)
    t_agg["xg_against"] = t_agg["xg_against"].round(2)

    if not players_df.empty:
        p_team = players_df.groupby("team", as_index=False).agg(
            squad_players=("player_id", "nunique"),
            player_goals=("goals", "sum"),
            player_assists=("assists", "sum"),
            avg_rating=("rating", "mean"),
            pass_accuracy=("pass_accuracy", "mean"),
            tackles=("tackles", "sum"),
            interceptions=("interceptions", "sum"),
            key_passes=("key_passes", "sum"),
            shots_on_target=("shots_on_target", "sum"),
        )
        p_team["avg_rating"] = p_team["avg_rating"].round(2)
        p_team["pass_accuracy"] = p_team["pass_accuracy"].round(1)
        merged = t_agg.merge(p_team, on="team", how="left")
    else:
        merged = t_agg

    return merged.sort_values(["points", "goal_difference", "goals_scored"], ascending=False).reset_index(drop=True)
