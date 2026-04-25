from typing import List, Optional

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.player import Player
from app.schemas.schemas import PlayerCreate, PlayerUpdate


def get_all_players(
    db: Session,
    team_id: Optional[int] = None,
    position: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
) -> List[Player]:
    q = db.query(Player)
    if team_id:
        q = q.filter(Player.team_id == team_id)
    if position:
        q = q.filter(Player.position == position)
    return q.order_by(Player.name).offset(skip).limit(limit).all()


def get_player_by_id(db: Session, player_id: int) -> Player:
    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    return player


def get_top_scorers(db: Session, limit: int = 10) -> List[Player]:
    return (
        db.query(Player)
        .order_by(Player.goals.desc(), Player.assists.desc())
        .limit(limit)
        .all()
    )


def create_player(db: Session, data: PlayerCreate) -> Player:
    player = Player(**data.model_dump())
    db.add(player)
    db.commit()
    db.refresh(player)
    return player


def update_player(db: Session, player_id: int, data: PlayerUpdate) -> Player:
    player = get_player_by_id(db, player_id)
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(player, field, value)
    db.commit()
    db.refresh(player)
    return player


def delete_player(db: Session, player_id: int) -> None:
    player = get_player_by_id(db, player_id)
    db.delete(player)
    db.commit()
