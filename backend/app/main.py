"""FastAPI application entry point for Pitch Insight."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.data.loader import get_dataset_bundle
from app.api import overview, players, teams, matches, positions, analytics, explorer, filters as filters_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Pre-warm cache on startup
    get_dataset_bundle()
    yield


app = FastAPI(
    title="Pitch Insight – Football Analytics API",
    description="Professional football analytics engine serving the Pitch Insight dashboard.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(filters_router.router, prefix="/api/filters", tags=["Filters"])
app.include_router(overview.router, prefix="/api/overview", tags=["Overview"])
app.include_router(players.router, prefix="/api/players", tags=["Players"])
app.include_router(teams.router, prefix="/api/teams", tags=["Teams"])
app.include_router(matches.router, prefix="/api/matches", tags=["Matches"])
app.include_router(positions.router, prefix="/api/positions", tags=["Positions"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(explorer.router, prefix="/api/explorer", tags=["Explorer"])


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "pitch-insight-api"}
