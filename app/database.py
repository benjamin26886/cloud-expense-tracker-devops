"""
Database configuration and session management for the Cloud Expense Tracker API.

Note: Using SQLite as a local/test fallback so that running pytest in GitHub Actions CI
doesn't require spinning up a live PostgreSQL service container unless we want to test full integration.
In Docker Compose and AWS production (RDS), DATABASE_URL is overridden via environment variables.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings

# SQLite requires check_same_thread=False when used with FastAPI because FastAPI
# can handle single request dependencies across multiple threads in a threadpool.
connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    # pool_pre_ping checks if the DB connection is still alive before using it,
    # which prevents "server closed the connection unexpectedly" errors with AWS RDS!
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    FastAPI dependency that yields a SQLAlchemy database session per request
    and guarantees it is closed afterwards, even if an exception occurs.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
