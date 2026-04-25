from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.match import Match, MatchStatus
from app.models.player import Player
from app.models.standing import Standing
from app.models.team import Team
from app.schemas.schemas import DashboardStats, PlayerOut, StandingOut
from app.services.standing_service import get_standings_table


def get_dashboard_stats(db: Session) -> DashboardStats:
    total_teams = db.query(func.count(Team.id)).scalar()
    total_players = db.query(func.count(Player.id)).scalar()
    total_matches = db.query(func.count(Match.id)).scalar()
    completed = db.query(func.count(Match.id)).filter(Match.status == MatchStatus.COMPLETED).scalar()
    scheduled = db.query(func.count(Match.id)).filter(Match.status == MatchStatus.SCHEDULED).scalar()
    total_goals = db.query(
        func.coalesce(func.sum(Match.home_goals), 0) + func.coalesce(func.sum(Match.away_goals), 0)
    ).filter(Match.status == MatchStatus.COMPLETED).scalar() or 0

    top_scorer = (
        db.query(Player).order_by(Player.goals.desc(), Player.assists.desc()).first()
    )

    standings = get_standings_table(db)
    leader = standings[0] if standings else None

    return DashboardStats(
        total_teams=total_teams,
        total_players=total_players,
        total_matches=total_matches,
        completed_matches=completed,
        scheduled_matches=scheduled,
        total_goals=int(total_goals),
        top_scorer=PlayerOut.model_validate(top_scorer) if top_scorer else None,
        leader=leader,
    )


def get_goals_trend(db: Session, season: str = "2024-25"):
    """Goals per matchday for charting."""
    results = (
        db.query(Match.matchday, func.sum(Match.home_goals + Match.away_goals).label("goals"))
        .filter(Match.status == MatchStatus.COMPLETED, Match.season == season, Match.matchday.isnot(None))
        .group_by(Match.matchday)
        .order_by(Match.matchday)
        .all()
    )
    return [{"matchday": r.matchday, "goals": int(r.goals)} for r in results]


def get_team_performance(db: Session):
    """Win/draw/loss breakdown per team for charts."""
    standings = (
        db.query(Standing, Team.name)
        .join(Team, Standing.team_id == Team.id)
        .all()
    )
    return [
        {
            "team": name,
            "won": s.won,
            "drawn": s.drawn,
            "lost": s.lost,
            "points": s.points,
        }
        for s, name in standings
    ]
