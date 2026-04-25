import enum
from datetime import date, datetime

from sqlalchemy import CheckConstraint, Date, DateTime, Enum, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Position(str, enum.Enum):
    GOALKEEPER = "goalkeeper"
    DEFENDER = "defender"
    MIDFIELDER = "midfielder"
    FORWARD = "forward"


class Player(Base):
    __tablename__ = "players"
    __table_args__ = (
        CheckConstraint("goals >= 0", name="chk_goals_non_negative"),
        CheckConstraint("assists >= 0", name="chk_assists_non_negative"),
        CheckConstraint("yellow_cards >= 0", name="chk_yellow_cards_non_negative"),
        CheckConstraint("red_cards >= 0", name="chk_red_cards_non_negative"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    position: Mapped[Position] = mapped_column(Enum(Position), nullable=False)
    jersey_number: Mapped[int] = mapped_column(Integer, nullable=True)
    nationality: Mapped[str] = mapped_column(String(60), nullable=True)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=True)
    goals: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    assists: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    yellow_cards: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    red_cards: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    photo_url: Mapped[str] = mapped_column(String(255), nullable=True)
    team_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("teams.id", ondelete="SET NULL"), nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    team = relationship("Team", back_populates="players")
