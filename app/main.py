"""FastAPI application entry point."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.api.v1 import api_router
from app.core.config import get_settings

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: verify DB connectivity and ensure sequences exist for PK columns
    from app.db.session import engine
    from sqlalchemy import text
    async with engine.begin() as conn:
        # Create sequences for tables that were created without SERIAL/autoincrement
        tables_and_pks = [
            ("meeting", "meeting_id"),
            ("qbr", "qbr_id"),
            ("initiatives", "initiative_id"),
            ("risks", "risk_id"),
            ("action_item", "action_id"),
            ("strategic_planning", "opportunity_id"),
            ("revenue_table", "sow_number"),
        ]
        for table, pk in tables_and_pks:
            seq = f"{table}_{pk}_seq"
            await conn.execute(text(f"CREATE SEQUENCE IF NOT EXISTS {seq}"))
            await conn.execute(text(
                f"ALTER TABLE {table} ALTER COLUMN {pk} SET DEFAULT nextval('{seq}')"
            ))
            await conn.execute(text(
                f"SELECT setval('{seq}', COALESCE((SELECT MAX({pk})::bigint FROM {table}), 0) + 1, false)"
            ))
    yield
    # Shutdown
    await engine.dispose()


app = FastAPI(
    title="CS360",
    description=(
        "FastAPI backend for the Customer & Account Management Platform. "
        "Covers Admin, Meta, Customer Master, Customer Profile & Subscription, and Account Management."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# ── CORS ───────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type"],
)

# ── Global error handlers ──────────────────────────────────────────────────────

@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    import logging
    logging.getLogger("app").error(f"IntegrityError on {request.url}: {exc.orig}")
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": "A record with this value already exists (duplicate)."},
    )


@app.exception_handler(Exception)
async def generic_error_handler(request: Request, exc: Exception):
    import traceback, logging
    logging.getLogger("app").error(f"Unhandled error on {request.url}: {exc}\n{traceback.format_exc()}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred."},
    )


# ── Routers ────────────────────────────────────────────────────────────────────
app.include_router(api_router)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint - API information"""
    return {
        "application": "CS360",
        "version": "1.0.0",
        "description": "Customer & Account Management Platform API",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok"}
