# Task Management REST API

A production-grade REST API built with **FastAPI**, **PostgreSQL**, **SQLAlchemy**, and **Alembic**.  
Deployable on **Railway** in minutes.

---

## Features

- JWT authentication with **access + refresh token rotation**
- **bcrypt** password hashing via Passlib
- OAuth2 Bearer scheme
- **Role-based access control** — `admin` vs `user`
- Full CRUD for tasks with **soft delete** and **pagination**
- Task fields: title, description, priority, status, due date
- Alembic DB migrations
- Swagger UI at `/docs` · ReDoc at `/redoc`
- 12 REST endpoints across 3 resource groups

---

## Endpoints

| # | Method | Path | Auth | Description |
|---|--------|------|------|-------------|
| 1 | POST | `/api/v1/auth/register` | — | Register a new user |
| 2 | POST | `/api/v1/auth/login` | — | Login → access + refresh tokens |
| 3 | POST | `/api/v1/auth/refresh` | — | Rotate refresh token |
| 4 | POST | `/api/v1/auth/logout` | — | Invalidate refresh token |
| 5 | GET | `/api/v1/users/me` | User | Get own profile |
| 6 | PUT | `/api/v1/users/me` | User | Update name / password |
| 7 | GET | `/api/v1/users/` | Admin | List all users |
| 8 | DELETE | `/api/v1/users/{id}` | Admin | Deactivate a user |
| 9 | POST | `/api/v1/tasks/` | User | Create a task |
| 10 | GET | `/api/v1/tasks/` | User | List own tasks (paginated) |
| 11 | GET | `/api/v1/tasks/{id}` | User | Get single task |
| 12 | PUT | `/api/v1/tasks/{id}` | User | Update a task |
| 13 | DELETE | `/api/v1/tasks/{id}` | User | Soft-delete a task |
| + | GET | `/api/v1/tasks/admin/all` | Admin | List all tasks |

---

## Quick Start (Local)

### 1. Clone & install

```bash
git clone <repo-url>
cd task-management-api
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env — set DATABASE_URL and a strong SECRET_KEY
```

Generate a secret key:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 3. Run DB migrations

```bash
alembic upgrade head
```

### 4. Start the server

```bash
uvicorn app.main:app --reload
```

Visit **http://localhost:8000/docs** for interactive Swagger UI.

---

## Deploy to Railway

1. Push your code to GitHub.
2. Create a new Railway project → **Deploy from GitHub repo**.
3. Add a **PostgreSQL** plugin inside Railway.
4. Set environment variables in Railway's dashboard (copy from `.env.example`).
5. Set the start command:  
   ```
   alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
6. Deploy — Railway will provide a public URL automatically.

---

## Project Structure

```
task-management-api/
├── app/
│   ├── main.py              # FastAPI app + router registration
│   ├── config.py            # Settings via pydantic-settings
│   ├── database.py          # SQLAlchemy engine + session
│   ├── models/
│   │   ├── user.py          # User model + UserRole enum
│   │   └── task.py          # Task model + Priority/Status enums
│   ├── schemas/
│   │   ├── user.py          # Pydantic request/response schemas
│   │   ├── task.py          # Pydantic request/response schemas
│   │   └── token.py         # Token schemas
│   ├── routers/
│   │   ├── auth.py          # Register / Login / Refresh / Logout
│   │   ├── users.py         # Profile + admin user management
│   │   └── tasks.py         # Full CRUD + admin view
│   ├── crud/
│   │   ├── user.py          # DB operations for users
│   │   └── task.py          # DB operations for tasks
│   └── core/
│       ├── security.py      # JWT + bcrypt helpers
│       └── deps.py          # FastAPI dependency injection
├── alembic/
│   ├── env.py
│   └── versions/
│       └── 001_initial_migration.py
├── alembic.ini
├── requirements.txt
└── .env.example
```

---

## Making an Admin User

After registering normally, run this SQL against your database:

```sql
UPDATE users SET role = 'admin' WHERE email = 'your@email.com';
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | FastAPI |
| ORM | SQLAlchemy 2.0 |
| Migrations | Alembic |
| Database | PostgreSQL |
| Auth | JWT (python-jose) + bcrypt (passlib) |
| Validation | Pydantic v2 |
| Deployment | Railway |
