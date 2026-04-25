# ⚽ Football League Management & Analytics System

A full-stack web application for managing football leagues — built with **FastAPI**, **MySQL**, and **React**.

---

## Tech Stack

| Layer     | Technology                          |
|-----------|-------------------------------------|
| Frontend  | React 18, React Router, Axios, Recharts, TailwindCSS |
| Backend   | Python 3.11, FastAPI, SQLAlchemy 2, Alembic |
| Database  | MySQL 8+, Triggers, Stored Procedures |
| Auth      | JWT (python-jose), bcrypt           |

---

## Project Structure

```
football-league/
├── backend/                  # FastAPI application
│   ├── app/
│   │   ├── api/v1/endpoints/ # Route handlers
│   │   ├── core/             # Config, security, dependencies
│   │   ├── db/               # DB session, base
│   │   ├── models/           # SQLAlchemy ORM models
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   ├── services/         # Business logic layer
│   │   └── utils/            # Helpers (pagination, etc.)
│   ├── alembic/              # Database migrations
│   ├── requirements.txt
│   └── main.py
│
├── frontend/                 # React application
│   ├── src/
│   │   ├── components/       # Reusable UI components
│   │   ├── pages/            # Route-level page components
│   │   ├── hooks/            # Custom React hooks
│   │   ├── services/         # Axios API service layer
│   │   ├── store/            # Global state (Context API)
│   │   └── utils/            # Formatters, constants
│   ├── package.json
│   └── tailwind.config.js
│
└── docker-compose.yml        # One-command dev environment
```

---

## Quick Start

### Option A — Docker (Recommended)

```bash
git clone <repo>
cd football-league
cp backend/.env.example backend/.env
docker-compose up --build
```

- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Frontend: http://localhost:5173

### Option B — Manual

**Backend:**
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # edit DB credentials
alembic upgrade head           # run migrations
python init_db.py              # seed triggers & sample data
uvicorn main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
cp .env.example .env.local     # set VITE_API_URL
npm run dev
```

---

## Default Users (after seeding)

| Role    | Email                   | Password   |
|---------|-------------------------|------------|
| Admin   | admin@league.com        | admin123   |
| Manager | manager@league.com      | manager123 |
| Viewer  | viewer@league.com       | viewer123  |

---

## API Endpoints Summary

| Resource   | Endpoints                                      |
|------------|------------------------------------------------|
| Auth       | POST /auth/login, POST /auth/register          |
| Teams      | CRUD /teams                                    |
| Players    | CRUD /players, GET /players/top-scorers        |
| Matches    | CRUD /matches, POST /matches/{id}/result       |
| Standings  | GET /standings, GET /standings/table           |
| Dashboard  | GET /dashboard/stats, GET /dashboard/trends    |
