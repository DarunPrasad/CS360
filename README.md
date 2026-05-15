# Customer & Account Management Platform — Backend

## Tech Stack
- **Framework**: FastAPI (async)
- **ORM**: SQLAlchemy 2.0 (async)
- **DB**: PostgreSQL via asyncpg
- **Auth**: JWT (python-jose) + bcrypt (passlib)
- **Migrations**: Alembic
- **Validation**: Pydantic v2

## Project Structure
```
backend/
├── app/
│   ├── api/v1/          # Route handlers grouped by module
│   │   ├── auth.py      # Login, logout, refresh
│   │   ├── users.py     # User management
│   │   ├── roles.py     # Roles & activities
│   │   ├── meta.py      # Lookup / dropdown tables
│   │   ├── customers.py # Customer master & contacts
│   │   ├── module31.py  # Contracts, SOW, CSAT, revenue
│   │   └── module34.py  # QBR, meetings, initiatives, risks, actions
│   ├── core/
│   │   ├── config.py    # Pydantic settings (reads .env)
│   │   └── security.py  # JWT creation/decoding, password hashing
│   ├── crud/            # DB query helpers
│   ├── db/
│   │   ├── session.py   # Async SQLAlchemy engine + Base
│   │   └── base.py      # Import aggregator for Alembic
│   ├── models/          # SQLAlchemy ORM models
│   ├── schemas/         # Pydantic request/response models
│   ├── dependencies.py  # Auth Depends, require_roles factory
│   └── main.py          # FastAPI app factory
├── alembic/             # DB migrations
├── alembic.ini
├── requirements.txt
└── .env.example
```

## Quick Start

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/macOS

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
copy .env.example .env
# Edit .env — set DATABASE_URL and SECRET_KEY

# 4. Run DB migrations (after creating PostgreSQL DB)
alembic upgrade head

# 5. Start the server
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc:       http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

## Authentication
All protected endpoints require `Authorization: Bearer <access_token>`.  
Obtain tokens via `POST /api/v1/auth/login` (OAuth2 form).

## Roles
| Role | Access |
|---|---|
| Admin | Full access |
| CSM | Customer data, contacts, CSAT, QBR, meetings, initiatives, risks, actions |
| Account Manager | Read customers, contracts, SOW, strategic planning |

## Security Notes
- Passwords hashed with bcrypt (cost ≥ 12)
- JWT access tokens expire in 30 min; refresh tokens in 7 days
- `password_hash` never returned in any API response
- CORS restricted to `ALLOWED_ORIGINS` env variable
- File uploads: MIME-type validated server-side, max 20 MB
- SQL injection prevented via SQLAlchemy ORM parameterised queries
- Rate limiting should be added via `slowapi` for auth endpoints in production
