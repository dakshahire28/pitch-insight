"""Cascading multi-dimensional filter engine."""
import pandas as pd
from app.models.schemas import FilterParams


def filter_players(df: pd.DataFrame, f: FilterParams) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame(columns=df.columns if df is not None else [])

    out = df
    if f.seasons:
        out = out[out["season"].isin(f.seasons)]
    if f.competitions:
        out = out[out["competition"].isin(f.competitions)]
    if f.teams:
        out = out[out["team"].isin(f.teams)]
    if f.positions:
        out = out[out["position"].isin(f.positions)]
    if f.nationalities:
        out = out[out["nationality"].isin(f.nationalities)]
    if f.players:
        out = out[out["player_name"].isin(f.players)]
    if f.min_minutes > 0:
        out = out[out["minutes_played"] >= f.min_minutes]
    if f.min_age is not None:
        out = out[out["age"] >= f.min_age]
    if f.max_age is not None:
        out = out[out["age"] <= f.max_age]
    if f.search and f.search.strip():
        q = f.search.strip()
        mask = (
            out["player_name"].str.contains(q, case=False, na=False)
            | out["team"].str.contains(q, case=False, na=False)
            | out["nationality"].str.contains(q, case=False, na=False)
        )
        out = out[mask]
    return out.reset_index(drop=True)


def filter_teams(df: pd.DataFrame, f: FilterParams) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame(columns=df.columns if df is not None else [])

    out = df
    if f.seasons:
        out = out[out["season"].isin(f.seasons)]
    if f.competitions:
        out = out[out["competition"].isin(f.competitions)]
    if f.teams:
        out = out[out["team"].isin(f.teams)]
    return out.reset_index(drop=True)


def filter_matches(df: pd.DataFrame, f: FilterParams) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame(columns=df.columns if df is not None else [])

    out = df
    if f.seasons:
        out = out[out["season"].isin(f.seasons)]
    if f.competitions:
        out = out[out["competition"].isin(f.competitions)]
    if f.teams:
        out = out[out["home_team"].isin(f.teams) | out["away_team"].isin(f.teams)]
    return out.reset_index(drop=True)


def cascading_options(players_df: pd.DataFrame, f: FilterParams) -> dict:
    """Compute cascading filter options from upstream selections (Season -> Competition -> Team -> Position -> Player)."""
    all_seasons = sorted(players_df["season"].unique().tolist())
    d = players_df
    if f.seasons:
        d = d[d["season"].isin(f.seasons)]
    all_competitions = sorted(d["competition"].unique().tolist())

    if f.competitions:
        d = d[d["competition"].isin(f.competitions)]
    all_teams = sorted(d["team"].unique().tolist())

    if f.teams:
        d = d[d["team"].isin(f.teams)]
    all_positions = [p for p in ["GK", "DEF", "MID", "FWD"] if p in d["position"].unique()]

    if f.positions:
        d = d[d["position"].isin(f.positions)]
    all_nationalities = sorted(d["nationality"].unique().tolist())
    all_players = sorted(d["player_name"].unique().tolist())

    return {
        "seasons": all_seasons,
        "competitions": all_competitions,
        "teams": all_teams,
        "positions": all_positions,
        "nationalities": all_nationalities,
        "players": all_players,
        "age_bounds": [int(players_df["age"].min()), int(players_df["age"].max())] if not players_df.empty else [18, 36],
        "max_minutes": int(players_df["minutes_played"].max()) if not players_df.empty else 3420,
    }
