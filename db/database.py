"""
Database Infrastructure — Credit Risk Intelligence Platform
============================================================
Provides database connectivity using SQLAlchemy 2.x.
Supports PostgreSQL in production and zero-dependency SQLite fallback for local development & testing.
"""
from __future__ import annotations

import logging
import os
from typing import Generator

from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker, Session

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    """Base ORM class for all database entities."""
    pass


# Default connection strings
POSTGRES_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/credit_risk_db"
)
SQLITE_FALLBACK_URL = os.getenv(
    "FALLBACK_DATABASE_URL",
    "sqlite:///./mlflow_experiments/credit_risk.db"
)

# Active engine and session factory references
engine: Engine | None = None
SessionLocal: sessionmaker[Session] | None = None


def get_db_url() -> str:
    """Return configured database URL or fallback."""
    url = os.getenv("DATABASE_URL")
    if url:
        return url.replace("postgresql+asyncpg://", "postgresql://").replace("sqlite+aiosqlite://", "sqlite://")
    use_postgres = os.getenv("USE_POSTGRES", "false").lower() == "true"
    return POSTGRES_URL if use_postgres else SQLITE_FALLBACK_URL


def init_db() -> Engine:
    """
    Initialize SQLAlchemy 2.x engine with connection pooling
    and automatic schema creation.
    """
    global engine, SessionLocal

    db_url = get_db_url()
    logger.info("Initializing database engine: %s", db_url.split("@")[-1])

    is_sqlite = db_url.startswith("sqlite")
    
    connect_args = {"check_same_thread": False} if is_sqlite else {}
    pool_kwargs = {} if is_sqlite else {"pool_size": 10, "max_overflow": 20, "pool_pre_ping": True}

    try:
        engine = create_engine(
            db_url,
            echo=False,
            connect_args=connect_args,
            **pool_kwargs,
        )
        
        SessionLocal = sessionmaker(
            bind=engine,
            class_=Session,
            expire_on_commit=False,
            autoflush=False,
        )

        Base.metadata.create_all(bind=engine)
        logger.info("Database schema initialized successfully.")
        return engine
    except Exception as exc:
        logger.warning("Failed to initialize primary db engine (%s). Using in-memory fallback.", exc)
        fallback_engine = create_engine("sqlite:///:memory:", echo=False, connect_args={"check_same_thread": False})
        SessionLocal = sessionmaker(bind=fallback_engine, class_=Session, expire_on_commit=False)
        Base.metadata.create_all(bind=fallback_engine)
        engine = fallback_engine
        return engine


def get_db_session() -> Generator[Session, None, None]:
    """Dependency injection generator for FastAPI route handlers."""
    if SessionLocal is None:
        init_db()
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
