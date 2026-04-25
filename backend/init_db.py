"""
init_db.py — Creates all tables, seeds sample data, and installs MySQL triggers.
Run: python init_db.py

Trigger creation notes:
  - Requires either SUPER privilege OR log_bin_trust_function_creators = 1
  - If trigger creation fails (e.g. cloud DB without SUPER), the script falls back
    gracefully — all standings updates are still handled by Python (match_service.py)
  - The trigger is a DB-level safety net, not the primary update mechanism
"""
import sys
from datetime import datetime, timedelta

from sqlalchemy import text

from app.core.security import get_password_hash
from app.db.base import Base
from app.db.session import SessionLocal, engine

# Import all models so Base knows about them
from app.models.user import User, UserRole
from app.models.team import Team
from app.models.player import Player, Position
from app.models.match import Match, MatchStatus
from app.models.standing import Standing


def create_tables():
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    print("  ✓ Tables created")


def try_set_log_bin_trust(db):
    """
    Attempt to set log_bin_trust_function_creators = 1.
    Works on local MySQL where the user has SUPER / SYSTEM_VARIABLES_ADMIN.
    Silently skipped on restricted cloud DBs — trigger creation will try anyway
    using the MODIFIES SQL DATA characteristic instead.
    """
    try:
        db.execute(text("SET GLOBAL log_bin_trust_function_creators = 1"))
        db.commit()
        print("  ✓ log_bin_trust_function_creators = 1 set")
        return True
    except Exception:
        print("  ℹ  Could not set log_bin_trust_function_creators (restricted DB) — trying without")
        return False


def install_triggers(db):
    """
    Install the after-match trigger.

    The MODIFIES SQL DATA characteristic satisfies MySQL's requirement when
    binary logging is enabled and the user does NOT have SUPER privilege.

    If trigger creation still fails (e.g. PlanetScale which disallows triggers
    entirely), the error is caught and the script continues — standings are
    still updated correctly by Python's match_service.py.
    """
    print("Installing MySQL trigger...")

    try:
        db.execute(text("DROP TRIGGER IF EXISTS trg_after_match_result"))
        db.commit()
    except Exception as e:
        print(f"  ⚠  Could not drop existing trigger: {e}")

    # MODIFIES SQL DATA is the key characteristic that satisfies MySQL's
    # binary-logging restriction without needing SUPER privilege.
    trigger_sql = """
    CREATE TRIGGER trg_after_match_result
    AFTER UPDATE ON matches
    FOR EACH ROW
    MODIFIES SQL DATA
    BEGIN
        -- Only fire when match transitions to COMPLETED and goals are set
        IF NEW.status = 'completed' AND OLD.status != 'completed'
           AND NEW.home_goals IS NOT NULL AND NEW.away_goals IS NOT NULL THEN

            -- Ensure standing rows exist (INSERT IGNORE is safe to re-run)
            INSERT IGNORE INTO standings
                (team_id, season, played, won, drawn, lost, goals_for, goals_against, points)
            VALUES
                (NEW.home_team_id, NEW.season, 0, 0, 0, 0, 0, 0, 0),
                (NEW.away_team_id, NEW.season, 0, 0, 0, 0, 0, 0, 0);

            -- Update played count and goals
            UPDATE standings
            SET played        = played + 1,
                goals_for     = goals_for + NEW.home_goals,
                goals_against = goals_against + NEW.away_goals
            WHERE team_id = NEW.home_team_id;

            UPDATE standings
            SET played        = played + 1,
                goals_for     = goals_for + NEW.away_goals,
                goals_against = goals_against + NEW.home_goals
            WHERE team_id = NEW.away_team_id;

            -- Win / Draw / Loss points (3-1-0 system)
            IF NEW.home_goals > NEW.away_goals THEN
                UPDATE standings
                SET won = won + 1, points = points + 3
                WHERE team_id = NEW.home_team_id;

                UPDATE standings
                SET lost = lost + 1
                WHERE team_id = NEW.away_team_id;

            ELSEIF NEW.home_goals < NEW.away_goals THEN
                UPDATE standings
                SET lost = lost + 1
                WHERE team_id = NEW.home_team_id;

                UPDATE standings
                SET won = won + 1, points = points + 3
                WHERE team_id = NEW.away_team_id;

            ELSE
                UPDATE standings
                SET drawn = drawn + 1, points = points + 1
                WHERE team_id = NEW.home_team_id;

                UPDATE standings
                SET drawn = drawn + 1, points = points + 1
                WHERE team_id = NEW.away_team_id;
            END IF;
        END IF;
    END
    """

    try:
        db.execute(text(trigger_sql))
        db.commit()
        print("  ✓ Trigger trg_after_match_result installed")
    except Exception as e:
        err = str(e)
        if "1419" in err or "SUPER" in err or "log_bin" in err:
            print(
                "\n  ⚠  Trigger creation blocked by DB privilege restriction.\n"
                "  The application still works correctly — standings are updated\n"
                "  by Python (match_service.py) on every result recorded.\n"
                "\n"
                "  To enable the trigger as a DB-level safety net, choose one:\n"
                "\n"
                "  Option A — Local MySQL (run as root):\n"
                "    SET GLOBAL log_bin_trust_function_creators = 1;\n"
                "\n"
                "  Option B — my.cnf / my.ini (permanent):\n"
                "    [mysqld]\n"
                "    log_bin_trust_function_creators = 1\n"
                "\n"
                "  Option C — Docker Compose (already configured):\n"
                "    See docker-compose.yml — the MySQL service already passes\n"
                "    --log_bin_trust_function_creators=1 as a command argument.\n"
            )
        else:
            print(f"  ⚠  Trigger creation failed with unexpected error: {e}")
            print("  Continuing — standings updates handled by application layer.")


def seed_users(db):
    print("Seeding users...")
    users = [
        User(username="admin",   email="admin@league.com",
             hashed_password=get_password_hash("admin123"),   role=UserRole.ADMIN),
        User(username="manager", email="manager@league.com",
             hashed_password=get_password_hash("manager123"), role=UserRole.MANAGER),
        User(username="viewer",  email="viewer@league.com",
             hashed_password=get_password_hash("viewer123"),  role=UserRole.VIEWER),
    ]
    added = 0
    for u in users:
        if not db.query(User).filter(User.email == u.email).first():
            db.add(u)
            added += 1
    db.commit()
    print(f"  ✓ {added} users seeded")


def seed_teams(db):
    print("Seeding teams...")
    teams_data = [
        dict(name="Arsenal FC",        short_name="ARS", coach="Mikel Arteta",
             stadium="Emirates Stadium",            founded_year=1886),
        dict(name="Chelsea FC",         short_name="CHE", coach="Enzo Maresca",
             stadium="Stamford Bridge",             founded_year=1905),
        dict(name="Liverpool FC",       short_name="LIV", coach="Arne Slot",
             stadium="Anfield",                     founded_year=1892),
        dict(name="Manchester City",    short_name="MCI", coach="Pep Guardiola",
             stadium="Etihad Stadium",              founded_year=1880),
        dict(name="Tottenham Hotspur",  short_name="TOT", coach="Ange Postecoglou",
             stadium="Tottenham Hotspur Stadium",   founded_year=1882),
        dict(name="Manchester United",  short_name="MUN", coach="Ruben Amorim",
             stadium="Old Trafford",                founded_year=1878),
    ]
    created = []
    for td in teams_data:
        if not db.query(Team).filter(Team.name == td["name"]).first():
            team = Team(**td)
            db.add(team)
            db.flush()
            db.add(Standing(team_id=team.id))
            created.append(team)
    db.commit()
    print(f"  ✓ {len(created)} teams seeded")
    return db.query(Team).all()


def seed_players(db, teams):
    print("Seeding players...")
    team_map = {t.short_name: t.id for t in teams}

    players_data = [
        dict(name="Bukayo Saka",      position=Position.FORWARD,    team_id=team_map["ARS"],
             jersey_number=7,  nationality="English",    goals=14, assists=11),
        dict(name="Martin Ødegaard",  position=Position.MIDFIELDER,  team_id=team_map["ARS"],
             jersey_number=8,  nationality="Norwegian",  goals=8,  assists=9),
        dict(name="William Saliba",   position=Position.DEFENDER,    team_id=team_map["ARS"],
             jersey_number=12, nationality="French",     goals=2,  assists=1),
        dict(name="Cole Palmer",      position=Position.MIDFIELDER,  team_id=team_map["CHE"],
             jersey_number=20, nationality="English",    goals=22, assists=11),
        dict(name="Nicolas Jackson",  position=Position.FORWARD,    team_id=team_map["CHE"],
             jersey_number=15, nationality="Senegalese", goals=14, assists=5),
        dict(name="Mohamed Salah",    position=Position.FORWARD,    team_id=team_map["LIV"],
             jersey_number=11, nationality="Egyptian",   goals=24, assists=13),
        dict(name="Virgil van Dijk",  position=Position.DEFENDER,    team_id=team_map["LIV"],
             jersey_number=4,  nationality="Dutch",      goals=3,  assists=2),
        dict(name="Erling Haaland",   position=Position.FORWARD,    team_id=team_map["MCI"],
             jersey_number=9,  nationality="Norwegian",  goals=27, assists=5),
        dict(name="Kevin De Bruyne",  position=Position.MIDFIELDER,  team_id=team_map["MCI"],
             jersey_number=17, nationality="Belgian",    goals=5,  assists=16),
        dict(name="Heung-min Son",    position=Position.FORWARD,    team_id=team_map["TOT"],
             jersey_number=7,  nationality="South Korean",goals=12,assists=8),
        dict(name="James Maddison",   position=Position.MIDFIELDER,  team_id=team_map["TOT"],
             jersey_number=10, nationality="English",    goals=7,  assists=10),
        dict(name="Marcus Rashford",  position=Position.FORWARD,    team_id=team_map["MUN"],
             jersey_number=10, nationality="English",    goals=7,  assists=4),
        dict(name="Bruno Fernandes",  position=Position.MIDFIELDER,  team_id=team_map["MUN"],
             jersey_number=8,  nationality="Portuguese", goals=9,  assists=8),
    ]

    added = 0
    for pd in players_data:
        if not db.query(Player).filter(Player.name == pd["name"]).first():
            db.add(Player(**pd))
            added += 1
    db.commit()
    print(f"  ✓ {added} players seeded")


def seed_matches(db, teams):
    print("Seeding matches...")
    team_map = {t.short_name: t.id for t in teams}
    base_date = datetime(2024, 8, 17, 15, 0)

    fixtures = [
        # (home, away, home_goals, away_goals, matchday)
        ("ARS", "MCI", 0, 2, 1),
        ("LIV", "CHE", 2, 1, 1),
        ("TOT", "MUN", 1, 0, 1),
        ("MCI", "CHE", 2, 0, 2),
        ("ARS", "LIV", 1, 1, 2),
        ("MUN", "TOT", 3, 0, 2),
        ("CHE", "TOT", 2, 2, 3),
        ("MCI", "MUN", 3, 1, 3),
        ("LIV", "ARS", 1, 2, 3),
        # Upcoming (no result yet)
        ("ARS", "TOT", None, None, 4),
        ("CHE", "LIV", None, None, 4),
        ("MUN", "MCI", None, None, 4),
    ]

    added = 0
    for home_s, away_s, hg, ag, md in fixtures:
        home_id = team_map[home_s]
        away_id = team_map[away_s]
        existing = db.query(Match).filter(
            Match.home_team_id == home_id,
            Match.away_team_id == away_id,
            Match.matchday == md,
        ).first()
        if existing:
            continue

        status = MatchStatus.COMPLETED if hg is not None else MatchStatus.SCHEDULED
        match = Match(
            home_team_id=home_id,
            away_team_id=away_id,
            match_date=base_date + timedelta(weeks=md - 1),
            matchday=md,
            season="2024-25",
            home_goals=hg,
            away_goals=ag,
            status=status,
        )
        db.add(match)
        added += 1

    db.commit()
    print(f"  ✓ {added} matches seeded")

    _recompute_standings(db)


def _recompute_standings(db):
    """Rebuild standings from all completed matches (idempotent)."""
    db.execute(text(
        "UPDATE standings SET played=0, won=0, drawn=0, lost=0, "
        "goals_for=0, goals_against=0, points=0"
    ))
    db.commit()

    completed = db.query(Match).filter(Match.status == MatchStatus.COMPLETED).all()
    for m in completed:
        home_s = db.query(Standing).filter(Standing.team_id == m.home_team_id).first()
        away_s = db.query(Standing).filter(Standing.team_id == m.away_team_id).first()
        if not home_s or not away_s:
            continue

        hg, ag = m.home_goals, m.away_goals
        home_s.played += 1;  away_s.played += 1
        home_s.goals_for    += hg;  home_s.goals_against += ag
        away_s.goals_for    += ag;  away_s.goals_against += hg

        if hg > ag:
            home_s.won    += 1;  home_s.points += 3;  away_s.lost  += 1
        elif ag > hg:
            away_s.won    += 1;  away_s.points += 3;  home_s.lost  += 1
        else:
            home_s.drawn  += 1;  home_s.points += 1
            away_s.drawn  += 1;  away_s.points += 1

    db.commit()
    print("  ✓ Standings recomputed from completed matches")


if __name__ == "__main__":
    db = SessionLocal()
    try:
        create_tables()
        try_set_log_bin_trust(db)
        install_triggers(db)
        seed_users(db)
        teams = seed_teams(db)
        seed_players(db, teams)
        seed_matches(db, teams)
        print("\n✅ Database initialised successfully!")
        print("   Login: admin@league.com / admin123")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        db.rollback()
        sys.exit(1)
    finally:
        db.close()
