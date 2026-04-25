from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.schemas import DashboardStats, StandingOut
from app.services import standing_service, dashboard_service

# ─── Standings ────────────────────────────────────────────────────────────────
standings_router = APIRouter(prefix="/standings", tags=["standings"])


@standings_router.get("/", response_model=List[StandingOut])
def get_standings(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return standing_service.get_standings_table(db)


# ─── Dashboard ────────────────────────────────────────────────────────────────
dashboard_router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@dashboard_router.get("/stats", response_model=DashboardStats)
def dashboard_stats(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return dashboard_service.get_dashboard_stats(db)


@dashboard_router.get("/goals-trend")
def goals_trend(
    season: str = "2024-25",
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return dashboard_service.get_goals_trend(db, season)


@dashboard_router.get("/team-performance")
def team_performance(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return dashboard_service.get_team_performance(db)
