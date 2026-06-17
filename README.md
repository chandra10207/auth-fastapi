# Auth API — FastAPI + PostgreSQL

A production-ready JWT Bearer token authentication API.

## Features

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/api/v1/auth/register` | POST | ❌ | Register new user |
| `/api/v1/auth/login` | POST | ❌ | Login → access + refresh tokens |
| `/api/v1/auth/refresh` | POST | ❌ | Refresh access token |
| `/api/v1/auth/logout` | POST | ✅ | Logout |
| `/api/v1/users/me` | GET | ✅ | Get own profile |
| `/api/v1/users/me` | PATCH | ✅ | Update profile |
| `/api/v1/users/me/change-password` | POST | ✅ | Change password |
| `/api/v1/users/me` | DELETE | ✅ | Delete own account |
| `/api/v1/users/` | GET | 🔒 Admin | List all users |
| `/api/v1/users/{id}` | GET | 🔒 Admin | Get user by ID |
| `/api/v1/users/{id}/activate` | PATCH | 🔒 Admin | Activate/deactivate |
| `/api/v1/users/{id}` | DELETE | 🔒 Admin | Delete user |

---

## Quick Start (Docker)

```bash
# 1. Clone and enter project
cd auth-api

# 2. Copy env file
cp .env.example .env
# Edit .env — at minimum change SECRET_KEY

# 3. Start everything
docker compose up -d

# API available at http://localhost:8000
# Swagger UI at http://localhost:8000/docs
```

---

## Local Development

### Prerequisites
- Python 3.11+
- PostgreSQL 14+

### Setup

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Mac
.venv\Scripts\activate # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit DATABASE_URL and SECRET_KEY in .env

# Run database migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --reload
```

---

## Usage Examples

### Register
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "email": "alice@example.com", "password": "Secret123"}'
```

**Response:**
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "password": "Secret123"}'
```

### Use Bearer Token
```bash
curl http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer eyJ..."
```

### Refresh Token
```bash
curl -X POST "http://localhost:8000/api/v1/auth/refresh?refresh_token=eyJ..."
```

### Change Password
```bash
curl -X POST http://localhost:8000/api/v1/users/me/change-password \
  -H "Authorization: Bearer eyJ..." \
  -H "Content-Type: application/json" \
  -d '{"current_password": "Secret123", "new_password": "NewSecret456"}'
```

---

## Password Requirements
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit
- Password length is limited by bcrypt to **72 bytes**

---

## Create the first superuser (admin)

The public `/auth/register` endpoint does **not** allow creating superusers. Create the initial admin account using the CLI script below, then use the admin endpoints.

```bash
# Ensure DATABASE_URL is set (from .env) and the DB is reachable
source .venv/bin/activate

python -m app.scripts.create_superuser \
  --username superadmin \
  --email chandra10207@gmail.com \
  --password 'P@ssword12345' \
  --full-name 'Chandra Pandey'
```

If the user already exists (e.g. you registered normally), promote them:

```bash
python -m app.scripts.create_superuser \
  --username superadmin \
  --email chandra10207@gmail.com \
  --password 'P@ssword12345' \
  --full-name 'Chandra Pandey' \
  --promote-existing
```

## Token Details
| Token | Default Lifetime | Configurable via |
|---|---|---|
| Access token | 30 minutes | `ACCESS_TOKEN_EXPIRE_MINUTES` |
| Refresh token | 7 days | `REFRESH_TOKEN_EXPIRE_DAYS` |

---

## Project Structure

```
auth-api/
├── app/
│   ├── main.py           # FastAPI app + lifespan
│   ├── config.py         # Settings (pydantic-settings)
│   ├── database.py       # Async SQLAlchemy engine + session
│   ├── core/
│   │   ├── security.py   # Password hashing + JWT helpers
│   │   └── dependencies.py # get_current_user etc.
│   ├── models/
│   │   └── user.py       # SQLAlchemy User model
│   ├── schemas/
│   │   └── user.py       # Pydantic request/response schemas
│   └── routers/
│       ├── auth.py       # /auth/* endpoints
│       └── users.py      # /users/* endpoints
├── alembic/              # Database migrations
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

---

## Production Checklist

- [ ] Set a strong `SECRET_KEY` (≥32 random characters)
- [ ] Set `DEBUG=false`
- [ ] Restrict `CORS` origins in `main.py`
- [ ] Add a Redis-backed token denylist for logout revocation
- [ ] Enable HTTPS (terminate at nginx/load balancer)
- [ ] Set `BCRYPT_ROUNDS=12` or higher
- [ ] Run `alembic upgrade head` before deploying new versions
