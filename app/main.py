"""
Main FastAPI application entry point for Cloud Expense Tracker.
Includes SQLAlchemy database persistence, Redis read-through caching with invalidation,
and deep dependency health checks for Docker/ALB monitoring.
"""

from typing import List, Optional
from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import cache, crud, models, schemas
from app.config import settings
from app.database import Base, engine, get_db

# Ensure database tables exist on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Cloud-native Expense Tracker REST API built with FastAPI, PostgreSQL, Redis, and Docker.",
)


@app.get("/", tags=["Root"])
def read_root():
    """Root welcome endpoint confirming the service is running."""
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "docs_url": "/docs",
    }


@app.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    """
    Deep health check reporting API status along with PostgreSQL/SQLite and Redis connectivity.
    Note: Running `SELECT 1` verifies our DB connection pool can actually talk to the database.
    """
    db_status = "connected"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "disconnected"

    redis_status = cache.check_redis_health()

    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "database": db_status,
        "redis": redis_status,
    }


@app.post(
    "/api/v1/expenses",
    response_model=schemas.ExpenseResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Expenses"],
)
def create_expense_endpoint(
    expense_in: schemas.ExpenseCreate,
    db: Session = Depends(get_db),
):
    """Create a new expense and invalidate the Redis summary cache."""
    expense = crud.create_expense(db=db, expense_in=expense_in)
    # Invalidate cached totals so the next GET /summary/stats recalculates fresh numbers
    cache.invalidate_summary_cache()
    return expense


@app.get(
    "/api/v1/expenses",
    response_model=List[schemas.ExpenseResponse],
    tags=["Expenses"],
)
def list_expenses_endpoint(
    skip: int = Query(0, ge=0, description="Number of records to skip for pagination"),
    limit: int = Query(100, ge=1, le=500, description="Max records to return"),
    category: Optional[str] = Query(None, description="Optional category filter"),
    db: Session = Depends(get_db),
):
    """List expenses with optional category filtering and pagination."""
    return crud.get_expenses(db=db, skip=skip, limit=limit, category=category)


@app.get(
    "/api/v1/expenses/summary/stats",
    response_model=schemas.ExpenseSummary,
    tags=["Expenses"],
)
def get_expense_summary_endpoint(db: Session = Depends(get_db)):
    """
    Get aggregated expense statistics.
    Uses a read-through Redis cache (60s TTL) with automatic fallback to SQL aggregation.
    """
    cached_summary = cache.get_cached_summary()
    if cached_summary is not None:
        return cached_summary

    fresh_summary = crud.get_expense_summary(db=db)
    cache.set_cached_summary(fresh_summary, ttl=60)
    return fresh_summary


@app.get(
    "/api/v1/expenses/{expense_id}",
    response_model=schemas.ExpenseResponse,
    tags=["Expenses"],
)
def get_expense_endpoint(expense_id: int, db: Session = Depends(get_db)):
    """Retrieve a single expense by its numeric ID."""
    expense = crud.get_expense_by_id(db=db, expense_id=expense_id)
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense with id {expense_id} not found",
        )
    return expense


@app.delete(
    "/api/v1/expenses/{expense_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Expenses"],
)
def delete_expense_endpoint(expense_id: int, db: Session = Depends(get_db)):
    """Delete an expense by ID and invalidate the Redis summary cache."""
    deleted = crud.delete_expense(db=db, expense_id=expense_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense with id {expense_id} not found",
        )
    cache.invalidate_summary_cache()
    return None
