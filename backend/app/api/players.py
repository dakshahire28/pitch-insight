"""Players API: list, profile, comparison, percentiles, Best XI."""
import math
from fastapi import APIRouter, Depends, HTTPException, Query
from app.api.deps import build_filter
from app.analytics.filters import filter_players
from app.analytics.metrics import aggregate_players
from app.analytics.rankings import compute_position_percentiles, select_best_xi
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
def list_players(f: FilterParams = Depends(build_filter), limit: int = Query(default=50, le=500), offset: int = 0):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    if fp.empty:
        return {"total": 0, "players": []}
    agg = aggregate_players(fp)
    total = len(agg)
    page = agg.sort_values(["rating", "goal_contributions", "minutes_played"], ascending=False).iloc[offset: offset + limit]
    return _clean({"total": total, "players": page.to_dict(orient="records")})


@router.get("/profile/{player_id}")
def player_profile(player_id: int, f: FilterParams = Depends(build_filter)):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    agg = aggregate_players(fp)
    row = agg[agg["player_id"] == player_id]
    if row.empty:
        raise HTTPException(status_code=404, detail=f"Player {player_id} not found in filtered dataset.")
    # Include per-season breakdown
    seasons_data = fp[fp["player_id"] == player_id].sort_values("season").to_dict(orient="records")
    profile = row.iloc[0].to_dict()
    profile["seasons"] = seasons_data
    return _clean(profile)


@router.get("/compare")
def compare_players(
    player_ids: list[int] = Query(default=[]),
    f: FilterParams = Depends(build_filter),
):
    if not player_ids:
        raise HTTPException(status_code=400, detail="Provide at least 1 player_id.")
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    agg = aggregate_players(fp)
    result = []
    for pid in player_ids:
        row = agg[agg["player_id"] == pid]
        if not row.empty:
            result.append(row.iloc[0].to_dict())
    return _clean(result)


@router.get("/percentiles/{player_id}")
def player_percentiles(player_id: int, min_minutes: int = 450, f: FilterParams = Depends(build_filter)):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    agg = aggregate_players(fp)
    return _clean(compute_position_percentiles(agg, player_id, min_minutes=min_minutes))


@router.get("/best-xi")
def best_xi(f: FilterParams = Depends(build_filter), min_minutes: int = 900):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    return _clean(select_best_xi(fp, min_minutes=min_minutes))


@router.get("/search")
def search_players(q: str = Query(default=""), limit: int = 20):
    b = get_dataset_bundle()
    if not q.strip():
        return []
    mask = (
        b.players["player_name"].str.contains(q, case=False, na=False)
        | b.players["team"].str.contains(q, case=False, na=False)
    )
    hits = b.players[mask]["player_name"].drop_duplicates().head(limit).tolist()
    return hits
