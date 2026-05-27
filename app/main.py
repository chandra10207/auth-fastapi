from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.database import create_tables
from app.routers import auth, users

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables if they don't exist
    await create_tables()
    yield
    # Shutdown: nothing to clean up for now


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
## Authentication API

A complete JWT-based authentication system built with FastAPI + PostgreSQL.

### Features
- **Register** — create a user account
- **Login** — get access + refresh Bearer tokens
- **Token refresh** — exchange a refresh token for new tokens
- **Profile management** — view and update your profile, change password
- **Admin endpoints** — list, activate/deactivate, delete users (superuser only)

### Authentication
All protected endpoints require an `Authorization: Bearer <access_token>` header.
""",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS — tighten origins for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")


@app.get("/", tags=["Health"])
async def root():
    return {"service": settings.app_name, "version": settings.app_version, "status": "ok"}


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy"}
