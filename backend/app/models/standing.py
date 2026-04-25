from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Standing(Base):
    __tablename__ = "standings"
    __table_args__ = (
        CheckConstraint("played >= 0", name="chk_played_non_negative"),
        CheckConstraint("won >= 0", name="chk_won_non_negative"),
        CheckConstraint("drawn >= 0", name="chk_drawn_non_negative"),
        CheckConstraint("lost >= 0", name="chk_lost_non_negative"),
        CheckConstraint("goals_for >= 0", name="chk_gf_non_negative"),
        CheckConstraint("goals_against >= 0", name="chk_ga_non_negative"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    team_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("teams.id", ondelete="CASCADE"), unique=True, nullable=False, index=True
    )
    season: Mapped[str] = mapped_column(String(20), default="2024-25", nullable=False)
    played: Mapped[int] = mapped_column(Integer, default=0)
    won: Mapped[int] = mapped_column(Integer, default=0)
    drawn: Mapped[int] = mapped_column(Integer, default=0)
    lost: Mapped[int] = mapped_column(Integer, default=0)
    goals_for: Mapped[int] = mapped_column(Integer, default=0)
    goals_against: Mapped[int] = mapped_column(Integer, default=0)
    points: Mapped[int] = mapped_column(Integer, default=0)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    team = relationship("Team", back_populates="standing")

    @property
    def goal_difference(self) -> int:
        return self.goals_for - self.goals_against
