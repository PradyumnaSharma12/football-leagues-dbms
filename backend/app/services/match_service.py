from typing import List, Optional

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.match import Match, MatchStatus
from app.models.standing import Standing
from app.schemas.schemas import MatchCreate, MatchResultUpdate


def get_all_matches(
    db: Session,
    status: Optional[str] = None,
    season: Optional[str] = None,
    team_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 50,
) -> List[Match]:
    q = db.query(Match)
    if status:
        q = q.filter(Match.status == status)
    if season:
        q = q.filter(Match.season == season)
    if team_id:
        q = q.filter(
            (Match.home_team_id == team_id) | (Match.away_team_id == team_id)
        )
    return q.order_by(Match.match_date.desc()).offset(skip).limit(limit).all()


def get_match_by_id(db: Session, match_id: int) -> Match:
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    return match


def create_match(db: Session, data: MatchCreate) -> Match:
    if data.home_team_id == data.away_team_id:
        raise HTTPException(status_code=400, detail="Home and away teams must differ")

    # Check for duplicate fixture on same date
    existing = (
        db.query(Match)
        .filter(
            Match.home_team_id == data.home_team_id,
            Match.away_team_id == data.away_team_id,
            Match.match_date == data.match_date,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Fixture already scheduled for this date")

    match = Match(**data.model_dump())
    db.add(match)
    db.commit()
    db.refresh(match)
    return match


def record_result(db: Session, match_id: int, data: MatchResultUpdate) -> Match:
    match = get_match_by_id(db, match_id)

    if match.status == MatchStatus.COMPLETED:
        # Reverse old result before applying new one
        _reverse_standing(db, match)

    match.home_goals = data.home_goals
    match.away_goals = data.away_goals
    match.status = MatchStatus.COMPLETED

    _update_standing(db, match)
    db.commit()
    db.refresh(match)
    return match


def delete_match(db: Session, match_id: int) -> None:
    match = get_match_by_id(db, match_id)
    if match.status == MatchStatus.COMPLETED:
        _reverse_standing(db, match)
        db.commit()
    db.delete(match)
    db.commit()


# ─── Internal helpers ─────────────────────────────────────────────────────────

def _get_or_create_standing(db: Session, team_id: int) -> Standing:
    standing = db.query(Standing).filter(Standing.team_id == team_id).first()
    if not standing:
        standing = Standing(team_id=team_id)
        db.add(standing)
        db.flush()
    return standing


def _update_standing(db: Session, match: Match) -> None:
    home = _get_or_create_standing(db, match.home_team_id)
    away = _get_or_create_standing(db, match.away_team_id)

    hg, ag = match.home_goals, match.away_goals

    home.played += 1
    away.played += 1
    home.goals_for += hg
    home.goals_against += ag
    away.goals_for += ag
    away.goals_against += hg

    if hg > ag:          # Home win
        home.won += 1
        home.points += 3
        away.lost += 1
    elif hg < ag:        # Away win
        away.won += 1
        away.points += 3
        home.lost += 1
    else:                # Draw
        home.drawn += 1
        away.drawn += 1
        home.points += 1
        away.points += 1


def _reverse_standing(db: Session, match: Match) -> None:
    """Undo a previously recorded result."""
    home = _get_or_create_standing(db, match.home_team_id)
    away = _get_or_create_standing(db, match.away_team_id)

    hg, ag = match.home_goals, match.away_goals

    home.played -= 1
    away.played -= 1
    home.goals_for -= hg
    home.goals_against -= ag
    away.goals_for -= ag
    away.goals_against -= hg

    if hg > ag:
        home.won -= 1
        home.points -= 3
        away.lost -= 1
    elif hg < ag:
        away.won -= 1
        away.points -= 3
        home.lost -= 1
    else:
        home.drawn -= 1
        away.drawn -= 1
        home.points -= 1
        away.points -= 1
