"""
Main FastAPI application entry point for Cloud Expense Tracker.
Now wired up with SQLAlchemy ORM endpoints for full CRUD operations and summary statistics.
"""

from typing import List, Optional
from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.config import settings
from app.database import Base, engine, get_db

# Automatically create tables on startup if they don't exist yet.
# Note: In a larger team production setup we would use Alembic migrations,
# but Base.metadata.create_all() keeps our portfolio service self-bootstrapping on fresh RDS instances.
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
def health_check():
    """
    Lightweight health check endpoint used by Docker HEALTHCHECK and AWS Application Load Balancer.
    """
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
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
    """Create a new expense item in the database."""
    return crud.create_expense(db=db, expense_in=expense_in)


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
    """Get aggregated expense count, total spend, and breakdown by category."""
    return crud.get_expense_summary(db=db)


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
    """Delete an expense by its numeric ID."""
    deleted = crud.delete_expense(db=db, expense_id=expense_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense with id {expense_id} not found",
        )
    return None
