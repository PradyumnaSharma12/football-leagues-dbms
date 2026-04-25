from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user, require_manager_or_admin
from app.models.user import User
from app.schemas.schemas import MatchCreate, MatchOut, MatchResultUpdate
from app.services import match_service

router = APIRouter(prefix="/matches", tags=["matches"])


@router.get("/", response_model=List[MatchOut])
def list_matches(
    status: Optional[str] = None,
    season: Optional[str] = None,
    team_id: Optional[int] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    matches = match_service.get_all_matches(db, status, season, team_id, skip, limit)
    return [_enrich(m) for m in matches]


@router.get("/{match_id}", response_model=MatchOut)
def get_match(
    match_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return _enrich(match_service.get_match_by_id(db, match_id))


@router.post("/", response_model=MatchOut, status_code=201)
def create_match(
    data: MatchCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_manager_or_admin),
):
    return _enrich(match_service.create_match(db, data))


@router.post("/{match_id}/result", response_model=MatchOut)
def record_result(
    match_id: int,
    data: MatchResultUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_manager_or_admin),
):
    return _enrich(match_service.record_result(db, match_id, data))


@router.delete("/{match_id}", status_code=204)
def delete_match(
    match_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_manager_or_admin),
):
    match_service.delete_match(db, match_id)


def _enrich(m):
    out = MatchOut.model_validate(m)
    out.home_team_name = m.home_team.name if m.home_team else None
    out.away_team_name = m.away_team.name if m.away_team else None
    return out
