"""Teams API: team table, squad breakdown, top performers."""
import math
from fastapi import APIRouter, Depends, HTTPException, Query
from app.api.deps import build_filter
from app.analytics.filters import filter_players, filter_teams
from app.analytics.metrics import aggregate_players, aggregate_teams
from app.data.loader import get_dataset_bundle
from app.models.schemas import FilterParams

router = APIRouter()


def _clean(obj):
    if isinstance(obj, dict):
        return {k: _clean(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_clean(v) for v in obj]
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return 0.0
    return obj


@router.get("/")
def list_teams(f: FilterParams = Depends(build_filter)):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    ft = filter_teams(b.teams, f)
    t = aggregate_teams(fp, ft)
    if t.empty:
        return []
    return _clean(t.to_dict(orient="records"))


@router.get("/{team_name}/squad")
def team_squad(team_name: str, f: FilterParams = Depends(build_filter)):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    squad_df = fp[fp["team"] == team_name]
    if squad_df.empty:
        raise HTTPException(status_code=404, detail=f"Team '{team_name}' not found.")
    agg = aggregate_players(squad_df)
    return _clean(agg.sort_values("rating", ascending=False).to_dict(orient="records"))


@router.get("/{team_name}/position-breakdown")
def team_position_breakdown(team_name: str, f: FilterParams = Depends(build_filter)):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    squad_df = fp[fp["team"] == team_name]
    if squad_df.empty:
        raise HTTPException(status_code=404, detail=f"Team '{team_name}' not found.")
    breakdown = squad_df.groupby("position").agg(
        player_count=("player_id", "nunique"),
        goals=("goals", "sum"),
        assists=("assists", "sum"),
        avg_rating=("rating", "mean"),
    ).reset_index()
    breakdown["avg_rating"] = breakdown["avg_rating"].round(2)
    return _clean(breakdown.to_dict(orient="records"))
