"""Matches API."""
import math
from fastapi import APIRouter, Depends, Query
from app.api.deps import build_filter
from app.analytics.filters import filter_matches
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
def list_matches(f: FilterParams = Depends(build_filter), limit: int = Query(default=50, le=500), offset: int = 0):
    b = get_dataset_bundle()
    fm = filter_matches(b.matches, f)
    total = len(fm)
    page = fm.sort_values("date", ascending=False).iloc[offset: offset + limit]
    return _clean({"total": total, "matches": page.to_dict(orient="records")})


@router.get("/summary")
def matches_summary(f: FilterParams = Depends(build_filter)):
    b = get_dataset_bundle()
    fm = filter_matches(b.matches, f)
    if fm.empty:
        return {"total_matches": 0, "total_goals": 0, "avg_goals_per_match": 0.0, "avg_home_xg": 0.0, "avg_away_xg": 0.0}
    total = len(fm)
    total_goals = int(fm["home_goals"].sum() + fm["away_goals"].sum())
    return _clean({
        "total_matches": total,
        "total_goals": total_goals,
        "avg_goals_per_match": round(total_goals / max(1, total), 2),
        "avg_home_xg": round(float(fm["home_xg"].mean()), 2),
        "avg_away_xg": round(float(fm["away_xg"].mean()), 2),
        "avg_home_possession": round(float(fm["home_possession"].mean()), 1),
    })
