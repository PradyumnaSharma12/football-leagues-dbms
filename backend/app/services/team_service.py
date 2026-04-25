from typing import List, Optional

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.team import Team
from app.models.standing import Standing
from app.schemas.schemas import TeamCreate, TeamUpdate


def get_all_teams(db: Session) -> List[Team]:
    return db.query(Team).order_by(Team.name).all()


def get_team_by_id(db: Session, team_id: int) -> Team:
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team


def create_team(db: Session, data: TeamCreate) -> Team:
    if db.query(Team).filter(Team.name == data.name).first():
        raise HTTPException(status_code=400, detail="Team name already exists")
    if db.query(Team).filter(Team.short_name == data.short_name).first():
        raise HTTPException(status_code=400, detail="Short name already exists")

    team = Team(**data.model_dump())
    db.add(team)
    db.flush()

    # Auto-create a standing row for this team
    standing = Standing(team_id=team.id)
    db.add(standing)
    db.commit()
    db.refresh(team)
    return team


def update_team(db: Session, team_id: int, data: TeamUpdate) -> Team:
    team = get_team_by_id(db, team_id)
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(team, field, value)
    db.commit()
    db.refresh(team)
    return team


def delete_team(db: Session, team_id: int) -> None:
    team = get_team_by_id(db, team_id)
    db.delete(team)
    db.commit()
