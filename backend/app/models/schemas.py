"""Pydantic schemas and filter specifications."""
from typing import Optional
from pydantic import BaseModel, Field


class FilterParams(BaseModel):
    seasons: list[str] = Field(default_factory=list)
    competitions: list[str] = Field(default_factory=list)
    teams: list[str] = Field(default_factory=list)
    positions: list[str] = Field(default_factory=list)
    players: list[str] = Field(default_factory=list)
    nationalities: list[str] = Field(default_factory=list)
    min_minutes: int = 0
    min_age: Optional[int] = None
    max_age: Optional[int] = None
    search: str = ""
