"""Data explorer API: paginated, sortable, filterable, exportable."""
import io
import math
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from app.api.deps import build_filter
from app.analytics.filters import filter_players
from app.analytics.metrics import aggregate_players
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
def explorer(
    f: FilterParams = Depends(build_filter),
    sort_by: str = Query(default="rating"),
    sort_asc: bool = Query(default=False),
    limit: int = Query(default=25, le=500),
    offset: int = Query(default=0, ge=0),
    aggregate: bool = Query(default=True),
):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    if fp.empty:
        return {"total": 0, "rows": [], "columns": []}

    df = aggregate_players(fp) if aggregate else fp
    if sort_by in df.columns:
        df = df.sort_values(sort_by, ascending=sort_asc)
    total = len(df)
    page = df.iloc[offset: offset + limit]
    cols = df.columns.tolist()
    return _clean({"total": total, "rows": page.to_dict(orient="records"), "columns": cols})


@router.get("/export")
def export_csv(f: FilterParams = Depends(build_filter), aggregate: bool = True):
    b = get_dataset_bundle()
    fp = filter_players(b.players, f)
    df = aggregate_players(fp) if aggregate else fp
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    buf.seek(0)
    return StreamingResponse(
        io.BytesIO(buf.getvalue().encode("utf-8")),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=pitch_insight_export.csv"},
    )
