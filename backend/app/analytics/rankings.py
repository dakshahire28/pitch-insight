"""Rankings, position-relative percentiles, and Best XI (4-3-3) selection."""
import pandas as pd
from app.config import AWARDS_MIN_MINUTES, DEFAULT_MIN_ELIGIBLE_MINUTES


def compute_position_percentiles(
    agg_df: pd.DataFrame,
    player_id: int,
    min_minutes: int = DEFAULT_MIN_ELIGIBLE_MINUTES,
) -> dict:
    """Compute within-position percentiles for a player among peers meeting min_minutes."""
    row = agg_df[agg_df["player_id"] == player_id]
    if row.empty:
        return {"eligible": False, "peer_count": 0, "percentiles": {}}

    player = row.iloc[0]
    pos = player["position"]
    peers = agg_df[(agg_df["position"] == pos) & (agg_df["minutes_played"] >= min_minutes)]
    if peers.empty or player_id not in set(peers["player_id"]):
        peers = agg_df[agg_df["position"] == pos]
        eligible = False
    else:
        eligible = True

    if pos == "GK":
        metrics = [
            ("save_percentage", "Save %", True),
            ("clean_sheets", "Clean Sheets", True),
            ("goals_conceded_p90", "Goals Conceded /90 (Low=Best)", False),
            ("pass_accuracy", "Pass Accuracy %", True),
            ("progressive_passes_p90", "Progressive Passes /90", True),
            ("rating", "Composite Rating", True),
        ]
    elif pos == "DEF":
        metrics = [
            ("defensive_actions_p90", "Defensive Actions /90", True),
            ("tackle_success_rate", "Tackle Win %", True),
            ("aerial_success_rate", "Aerial Win %", True),
            ("interceptions_p90", "Interceptions /90", True),
            ("progressive_passes_p90", "Progressive Passes /90", True),
            ("pass_accuracy", "Pass Accuracy %", True),
        ]
    elif pos == "MID":
        metrics = [
            ("goal_contributions_p90", "Goal Contrib /90", True),
            ("key_passes_p90", "Key Passes /90", True),
            ("progressive_passes_p90", "Progressive Passes /90", True),
            ("pass_accuracy", "Pass Accuracy %", True),
            ("recoveries_p90", "Recoveries /90", True),
            ("defensive_actions_p90", "Defensive Actions /90", True),
        ]
    else:  # FWD
        metrics = [
            ("goals_p90", "Goals /90", True),
            ("xg_p90", "xG /90", True),
            ("assists_p90", "Assists /90", True),
            ("shots_p90", "Shots /90", True),
            ("shot_conversion", "Shot Conversion %", True),
            ("key_passes_p90", "Key Passes /90", True),
        ]

    percentiles = {}
    for col, label, higher_is_better in metrics:
        series = peers[col].astype(float)
        val = float(player[col])
        if len(series) <= 1:
            pct = 50.0
        else:
            if higher_is_better:
                pct = float((series <= val).mean() * 100.0)
            else:
                pct = float((series >= val).mean() * 100.0)
        percentiles[col] = {
            "label": label,
            "value": round(val, 2),
            "percentile": round(pct, 1),
            "peer_avg": round(float(series.mean()), 2),
        }

    return {
        "eligible": eligible,
        "min_minutes_threshold": min_minutes,
        "position": pos,
        "peer_count": int(len(peers)),
        "percentiles": percentiles,
    }


def select_best_xi(df: pd.DataFrame, min_minutes: int = AWARDS_MIN_MINUTES) -> dict:
    """Select a 4-3-3 Best XI from filtered player records."""
    if df.empty:
        return {"formation": "4-3-3", "players": [], "missing": ["GK", "DEF", "MID", "FWD"], "min_minutes": min_minutes}

    from app.analytics.metrics import aggregate_players
    agg = aggregate_players(df)
    pool = agg[agg["minutes_played"] >= min_minutes]
    fallback_used = False
    if len(pool) < 11:
        pool = agg
        fallback_used = True

    ranked = pool.sort_values(["rating", "goal_contributions", "minutes_played"], ascending=False)
    formation = {"GK": 1, "DEF": 4, "MID": 3, "FWD": 3}
    selected = []
    missing = []
    for pos, count in formation.items():
        picks = ranked[ranked["position"] == pos].head(count)
        if len(picks) < count:
            missing.append(f"{pos} ({len(picks)}/{count})")
        for _, row in picks.iterrows():
            selected.append({
                "player_id": int(row["player_id"]),
                "player_name": str(row["player_name"]),
                "team": str(row["team"]),
                "position": str(row["position"]),
                "rating": float(row["rating"]),
                "goals": int(row["goals"]),
                "assists": int(row["assists"]),
                "minutes_played": int(row["minutes_played"]),
                "clean_sheets": int(row["clean_sheets"]),
            })

    return {
        "formation": "4-3-3",
        "players": selected,
        "missing": missing,
        "min_minutes": min_minutes,
        "fallback_used": fallback_used,
    }
