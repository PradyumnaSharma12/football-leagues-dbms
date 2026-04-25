from typing import List

from sqlalchemy.orm import Session, joinedload

from app.models.standing import Standing
from app.schemas.schemas import StandingOut


def get_standings_table(db: Session) -> List[StandingOut]:
    standings = (
        db.query(Standing)
        .options(joinedload(Standing.team))
        .all()
    )

    # Sort: points DESC, goal_difference DESC, goals_for DESC
    sorted_standings = sorted(
        standings,
        key=lambda s: (s.points, s.goals_for - s.goals_against, s.goals_for),
        reverse=True,
    )

    result = []
    for pos, s in enumerate(sorted_standings, start=1):
        result.append(
            StandingOut(
                position=pos,
                team_id=s.team_id,
                team_name=s.team.name,
                team_short_name=s.team.short_name,
                played=s.played,
                won=s.won,
                drawn=s.drawn,
                lost=s.lost,
                goals_for=s.goals_for,
                goals_against=s.goals_against,
                goal_difference=s.goals_for - s.goals_against,
                points=s.points,
            )
        )
    return result
