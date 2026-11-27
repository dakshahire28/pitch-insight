"""Cascading filter options endpoint."""
from fastapi import APIRouter, Depends
from app.api.deps import build_filter
from app.analytics.filters import cascading_options
from app.data.loader import get_dataset_bundle
from app.models.schemas import FilterParams

router = APIRouter()


@router.get("/options")
def filter_options(f: FilterParams = Depends(build_filter)):
    bundle = get_dataset_bundle()
    return cascading_options(bundle.players, f)
