from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, field_validator

from app.models.user import UserRole
from app.models.player import Position
from app.models.match import MatchStatus


# ─── Auth ────────────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"


# ─── User ─────────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: UserRole = UserRole.VIEWER

    @field_validator("password")
    @classmethod
    def password_constraints(cls, v):
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        # Warn early: bcrypt operates on the SHA-256 digest so any length works,
        # but we cap at 1024 chars to prevent DoS via enormous password strings.
        if len(v) > 1024:
            raise ValueError("Password must be 1024 characters or fewer")
        return v


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    role: UserRole
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Team ─────────────────────────────────────────────────────────────────────

class TeamCreate(BaseModel):
    name: str
    short_name: str
    coach: str
    stadium: str
    founded_year: Optional[int] = None
    logo_url: Optional[str] = None
    description: Optional[str] = None


class TeamUpdate(BaseModel):
    name: Optional[str] = None
    short_name: Optional[str] = None
    coach: Optional[str] = None
    stadium: Optional[str] = None
    founded_year: Optional[int] = None
    logo_url: Optional[str] = None
    description: Optional[str] = None


class TeamOut(BaseModel):
    id: int
    name: str
    short_name: str
    coach: str
    stadium: str
    founded_year: Optional[int]
    logo_url: Optional[str]
    description: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Player ───────────────────────────────────────────────────────────────────

class PlayerCreate(BaseModel):
    name: str
    position: Position
    team_id: Optional[int] = None
    jersey_number: Optional[int] = None
    nationality: Optional[str] = None
    date_of_birth: Optional[date] = None
    photo_url: Optional[str] = None


class PlayerUpdate(BaseModel):
    name: Optional[str] = None
    position: Optional[Position] = None
    team_id: Optional[int] = None
    jersey_number: Optional[int] = None
    nationality: Optional[str] = None
    date_of_birth: Optional[date] = None
    goals: Optional[int] = None
    assists: Optional[int] = None
    yellow_cards: Optional[int] = None
    red_cards: Optional[int] = None
    photo_url: Optional[str] = None


class PlayerOut(BaseModel):
    id: int
    name: str
    position: Position
    team_id: Optional[int]
    team_name: Optional[str] = None
    jersey_number: Optional[int]
    nationality: Optional[str]
    date_of_birth: Optional[date]
    goals: int
    assists: int
    yellow_cards: int
    red_cards: int
    photo_url: Optional[str]

    model_config = {"from_attributes": True}


# ─── Match ────────────────────────────────────────────────────────────────────

class MatchCreate(BaseModel):
    home_team_id: int
    away_team_id: int
    match_date: datetime
    venue: Optional[str] = None
    matchday: Optional[int] = None
    season: str = "2024-25"


class MatchResultUpdate(BaseModel):
    home_goals: int
    away_goals: int

    @field_validator("home_goals", "away_goals")
    @classmethod
    def non_negative(cls, v):
        if v < 0:
            raise ValueError("Goals cannot be negative")
        return v


class MatchOut(BaseModel):
    id: int
    home_team_id: int
    away_team_id: int
    home_team_name: Optional[str] = None
    away_team_name: Optional[str] = None
    match_date: datetime
    venue: Optional[str]
    status: MatchStatus
    home_goals: Optional[int]
    away_goals: Optional[int]
    matchday: Optional[int]
    season: str

    model_config = {"from_attributes": True}


# ─── Standing ─────────────────────────────────────────────────────────────────

class StandingOut(BaseModel):
    position: int
    team_id: int
    team_name: str
    team_short_name: str
    played: int
    won: int
    drawn: int
    lost: int
    goals_for: int
    goals_against: int
    goal_difference: int
    points: int

    model_config = {"from_attributes": True}


# ─── Dashboard ────────────────────────────────────────────────────────────────

class DashboardStats(BaseModel):
    total_teams: int
    total_players: int
    total_matches: int
    completed_matches: int
    scheduled_matches: int
    total_goals: int
    top_scorer: Optional[PlayerOut]
    leader: Optional[StandingOut]
