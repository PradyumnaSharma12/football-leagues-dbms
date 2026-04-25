from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user, require_manager_or_admin
from app.models.user import User
from app.schemas.schemas import TeamCreate, TeamOut, TeamUpdate
from app.services import team_service

router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("/", response_model=List[TeamOut])
def list_teams(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return team_service.get_all_teams(db)


@router.get("/{team_id}", response_model=TeamOut)
def get_team(
    team_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return team_service.get_team_by_id(db, team_id)


@router.post("/", response_model=TeamOut, status_code=201)
def create_team(
    data: TeamCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_manager_or_admin),
):
    return team_service.create_team(db, data)


@router.put("/{team_id}", response_model=TeamOut)
def update_team(
    team_id: int,
    data: TeamUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_manager_or_admin),
):
    return team_service.update_team(db, team_id, data)


@router.delete("/{team_id}", status_code=204)
def delete_team(
    team_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_manager_or_admin),
):
    team_service.delete_team(db, team_id)
