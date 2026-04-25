import enum
from datetime import datetime

from sqlalchemy import (
    CheckConstraint, DateTime, Enum, ForeignKey,
    Integer, String, UniqueConstraint, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class MatchStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    LIVE = "live"
    COMPLETED = "completed"
    POSTPONED = "postponed"
    CANCELLED = "cancelled"


class Match(Base):
    __tablename__ = "matches"
    __table_args__ = (
        # Prevent duplicate fixtures on the same date
        UniqueConstraint("home_team_id", "away_team_id", "match_date", name="uq_fixture"),
        CheckConstraint("home_goals >= 0", name="chk_home_goals_non_negative"),
        CheckConstraint("away_goals >= 0", name="chk_away_goals_non_negative"),
        CheckConstraint("home_team_id != away_team_id", name="chk_different_teams"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    home_team_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    away_team_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    match_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    venue: Mapped[str] = mapped_column(String(100), nullable=True)
    status: Mapped[MatchStatus] = mapped_column(
        Enum(MatchStatus), default=MatchStatus.SCHEDULED, nullable=False, index=True
    )
    home_goals: Mapped[int] = mapped_column(Integer, nullable=True)
    away_goals: Mapped[int] = mapped_column(Integer, nullable=True)
    matchday: Mapped[int] = mapped_column(Integer, nullable=True)
    season: Mapped[str] = mapped_column(String(20), default="2024-25", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    home_team = relationship("Team", foreign_keys=[home_team_id], back_populates="home_matches")
    away_team = relationship("Team", foreign_keys=[away_team_id], back_populates="away_matches")
