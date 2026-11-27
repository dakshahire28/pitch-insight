"""Positions analysis API."""
import math
from fastapi import APIRouter, Depends
from app.api.deps import build_filter
from app.analytics.filters import filter_players
from app.analytics.metrics import aggregate_players
from app.analytics.statistics import boxplot_stats_by_group, histogram_bins
from app.config import VALID_POSITIONS
from app.data.loader import get_dataset_bundle
from app.models.schemas import FilterParams

router = APIRouter()
POS_ORDER = ["GK", "DEF", "MID", "FWD"]


def _clean(obj):
    if isinstance(obj, dict):
        return {k: _clean(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_clean(v) for v in obj]
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return 0.0
    return obj


@router.get("/averages")
def position_averages(f: FilterParams = Depends(build_filter)):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    if fp.empty:
        return []
    agg = aggregate_players(fp)
    pos_avg = agg.groupby("position").agg(
        player_count=("player_id", "nunique"),
        goals=("goals", "mean"),
        assists=("assists", "mean"),
        goal_contributions=("goal_contributions", "mean"),
        goals_p90=("goals_p90", "mean"),
        assists_p90=("assists_p90", "mean"),
        shots_p90=("shots_p90", "mean"),
        xg_p90=("xg_p90", "mean"),
        shot_conversion=("shot_conversion", "mean"),
        pass_accuracy=("pass_accuracy", "mean"),
        key_passes_p90=("key_passes_p90", "mean"),
        progressive_passes_p90=("progressive_passes_p90", "mean"),
        tackles_p90=("tackles_p90", "mean"),
        interceptions_p90=("interceptions_p90", "mean"),
        defensive_actions_p90=("defensive_actions_p90", "mean"),
        aerial_success_rate=("aerial_success_rate", "mean"),
        saves_p90=("saves_p90", "mean"),
        save_percentage=("save_percentage", "mean"),
        rating=("rating", "mean"),
    ).reset_index().round(2)
    order = [p for p in POS_ORDER if p in pos_avg["position"].values]
    pos_avg["position"] = pos_avg["position"].astype(str)
    pos_avg = pos_avg.set_index("position").reindex(order).reset_index()
    return _clean(pos_avg.to_dict(orient="records"))


@router.get("/rating-boxplot")
def rating_boxplot(f: FilterParams = Depends(build_filter)):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    agg = aggregate_players(fp)
    return _clean(boxplot_stats_by_group(agg, "position", "rating", POS_ORDER))


@router.get("/top-performers")
def position_top_performers(f: FilterParams = Depends(build_filter), top_n: int = 5):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    if fp.empty:
        return {}
    agg = aggregate_players(fp)
    result = {}
    for pos in POS_ORDER:
        sub = agg[agg["position"] == pos]
        if sub.empty:
            result[pos] = []
            continue
        if pos == "GK":
            key = "save_percentage"
        elif pos == "DEF":
            key = "defensive_actions_p90"
        elif pos == "MID":
            key = "goal_contributions_p90"
        else:
            key = "goals_p90"
        top = sub.sort_values([key, "rating"], ascending=False).head(top_n)
        result[pos] = _clean(top[["player_id", "player_name", "team", "rating",
                                   "goals", "assists", "minutes_played", key]].to_dict(orient="records"))
    return result


@router.get("/distribution/{metric}")
def metric_distribution(metric: str, f: FilterParams = Depends(build_filter), position: str = ""):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    agg = aggregate_players(fp)
    if position and position in VALID_POSITIONS:
        agg = agg[agg["position"] == position]
    if agg.empty or metric not in agg.columns:
        return []
    return _clean(histogram_bins(agg[metric]))
