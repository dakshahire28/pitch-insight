"""Overview page API: KPIs, top scorers, season trends, position distribution."""
import math
from fastapi import APIRouter, Depends
from app.api.deps import build_filter
from app.analytics.filters import filter_matches, filter_players, filter_teams
from app.analytics.insights import generate_insights
from app.analytics.metrics import aggregate_players, aggregate_teams, compute_overview_kpis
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


@router.get("/kpis")
def kpis(f: FilterParams = Depends(build_filter)):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    ft = filter_teams(b.teams, f)
    fm = filter_matches(b.matches, f)
    return _clean(compute_overview_kpis(fp, ft, fm))


@router.get("/top-scorers")
def top_scorers(f: FilterParams = Depends(build_filter), limit: int = 10):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    if fp.empty:
        return []
    agg = aggregate_players(fp)
    top = agg.sort_values(["goals", "goal_contributions", "minutes_played"], ascending=False).head(limit)
    return _clean(top[["player_id", "player_name", "team", "position", "goals", "assists",
                        "goal_contributions", "minutes_played", "xg", "rating"]].to_dict(orient="records"))


@router.get("/top-assisters")
def top_assisters(f: FilterParams = Depends(build_filter), limit: int = 10):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    if fp.empty:
        return []
    agg = aggregate_players(fp)
    top = agg.sort_values(["assists", "goal_contributions", "minutes_played"], ascending=False).head(limit)
    return _clean(top[["player_id", "player_name", "team", "position", "assists", "goals",
                        "goal_contributions", "minutes_played", "xa", "rating"]].to_dict(orient="records"))


@router.get("/season-trend")
def season_trend(f: FilterParams = Depends(build_filter)):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    if fp.empty:
        return []
    trend = fp.groupby("season").agg(
        goals=("goals", "sum"),
        assists=("assists", "sum"),
        xg=("xg", "sum"),
        xa=("xa", "sum"),
        players=("player_id", "nunique"),
        avg_rating=("rating", "mean"),
    ).reset_index()
    trend["avg_rating"] = trend["avg_rating"].round(2)
    trend["xg"] = trend["xg"].round(1)
    trend["xa"] = trend["xa"].round(1)
    return _clean(trend.sort_values("season").to_dict(orient="records"))


@router.get("/position-distribution")
def position_distribution(f: FilterParams = Depends(build_filter)):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    if fp.empty:
        return []
    dist = fp.groupby("position").agg(
        player_count=("player_id", "nunique"),
        goals=("goals", "sum"),
        assists=("assists", "sum"),
        avg_rating=("rating", "mean"),
    ).reset_index()
    dist["avg_rating"] = dist["avg_rating"].round(2)
    return _clean(dist.to_dict(orient="records"))


@router.get("/insights")
def overview_insights(f: FilterParams = Depends(build_filter), min_minutes: int = 450):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    ft = filter_teams(b.teams, f)
    return _clean(generate_insights(fp, ft, min_minutes=min_minutes))
