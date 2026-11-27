"""Performance analytics API: scatter plots, correlations, outliers."""
import math
from fastapi import APIRouter, Depends, Query
from app.api.deps import build_filter
from app.analytics.filters import filter_players
from app.analytics.metrics import aggregate_players
from app.analytics.statistics import correlation_matrix, detect_outliers, linear_regression_summary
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


SCATTER_COLS = [
    "player_id", "player_name", "team", "position", "age", "minutes_played",
    "goals", "assists", "goal_contributions", "shots", "xg", "xa",
    "goals_p90", "assists_p90", "goal_contributions_p90", "shots_p90",
    "xg_p90", "xa_p90", "key_passes_p90", "progressive_passes_p90",
    "shot_conversion", "shooting_accuracy", "goals_minus_xg", "pass_accuracy",
    "defensive_actions_p90", "tackles_p90", "interceptions_p90",
    "aerial_success_rate", "save_percentage", "rating",
]


@router.get("/scatter")
def scatter(
    x: str = Query(default="xg_p90"),
    y: str = Query(default="goals_p90"),
    min_minutes: int = Query(default=0),
    f: FilterParams = Depends(build_filter),
):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    if fp.empty:
        return {"data": [], "regression": {}}
    agg = aggregate_players(fp)
    if min_minutes > 0:
        agg = agg[agg["minutes_played"] >= min_minutes]
    available = [c for c in SCATTER_COLS if c in agg.columns]
    keep = list(set(available + [x, y]))
    keep = [c for c in keep if c in agg.columns]
    sub = agg.dropna(subset=[x, y])
    reg = linear_regression_summary(sub, x, y)
    return _clean({
        "data": sub[keep].to_dict(orient="records"),
        "regression": reg,
        "x_col": x,
        "y_col": y,
    })


@router.get("/correlation")
def correlation(f: FilterParams = Depends(build_filter), min_minutes: int = 0):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    agg = aggregate_players(fp)
    if min_minutes > 0:
        agg = agg[agg["minutes_played"] >= min_minutes]
    cols = [
        "goals_p90", "assists_p90", "xg_p90", "xa_p90", "shots_p90",
        "shot_conversion", "key_passes_p90", "progressive_passes_p90",
        "pass_accuracy", "defensive_actions_p90", "tackles_p90",
        "interceptions_p90", "aerial_success_rate", "rating",
    ]
    outfield = agg[agg["position"] != "GK"]
    return _clean(correlation_matrix(outfield, cols))


@router.get("/outliers")
def outliers(
    metric: str = Query(default="goals_p90"),
    min_minutes: int = Query(default=450),
    f: FilterParams = Depends(build_filter),
):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    agg = aggregate_players(fp)
    eligible = agg[agg["minutes_played"] >= min_minutes] if min_minutes > 0 else agg
    if metric not in eligible.columns:
        return []
    return _clean(detect_outliers(eligible, metric))
