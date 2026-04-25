from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user, require_manager_or_admin
from app.models.user import User
from app.schemas.schemas import PlayerCreate, PlayerOut, PlayerUpdate
from app.services import player_service

router = APIRouter(prefix="/players", tags=["players"])


@router.get("/top-scorers", response_model=List[PlayerOut])
def top_scorers(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    players = player_service.get_top_scorers(db, limit)
    return _enrich(players)


@router.get("/", response_model=List[PlayerOut])
def list_players(
    team_id: Optional[int] = None,
    position: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    players = player_service.get_all_players(db, team_id, position, skip, limit)
    return _enrich(players)


@router.get("/{player_id}", response_model=PlayerOut)
def get_player(
    player_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    p = player_service.get_player_by_id(db, player_id)
    return _enrich_one(p)


@router.post("/", response_model=PlayerOut, status_code=201)
def create_player(
    data: PlayerCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_manager_or_admin),
):
    p = player_service.create_player(db, data)
    return _enrich_one(p)


@router.put("/{player_id}", response_model=PlayerOut)
def update_player(
    player_id: int,
    data: PlayerUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_manager_or_admin),
):
    p = player_service.update_player(db, player_id, data)
    return _enrich_one(p)


@router.delete("/{player_id}", status_code=204)
def delete_player(
    player_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_manager_or_admin),
):
    player_service.delete_player(db, player_id)


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _enrich_one(p):
    out = PlayerOut.model_validate(p)
    out.team_name = p.team.name if p.team else None
    return out


def _enrich(players):
    return [_enrich_one(p) for p in players]
