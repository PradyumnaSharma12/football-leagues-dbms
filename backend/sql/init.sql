-- This file runs once when the MySQL container first starts.
-- Tables are created by SQLAlchemy / Alembic, but we set charset here.

ALTER DATABASE football_league CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
