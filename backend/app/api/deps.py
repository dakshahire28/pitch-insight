"""Shared filter helper for all API routes."""
from typing import Optional
from fastapi import Query
from app.models.schemas import FilterParams


def build_filter(
    seasons: Optional[list[str]] = Query(default=None),
    competitions: Optional[list[str]] = Query(default=None),
    teams: Optional[list[str]] = Query(default=None),
    positions: Optional[list[str]] = Query(default=None),
    players: Optional[list[str]] = Query(default=None),
    nationalities: Optional[list[str]] = Query(default=None),
    min_minutes: int = Query(default=0, ge=0),
    min_age: Optional[int] = Query(default=None, ge=15),
    max_age: Optional[int] = Query(default=None, le=50),
    search: str = Query(default=""),
) -> FilterParams:
    return FilterParams(
        seasons=seasons or [],
        competitions=competitions or [],
        teams=teams or [],
        positions=positions or [],
        players=players or [],
        nationalities=nationalities or [],
        min_minutes=min_minutes,
        min_age=min_age,
        max_age=max_age,
        search=search,
    )
