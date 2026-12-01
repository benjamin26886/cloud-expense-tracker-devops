"""
CRUD (Create, Read, Update, Delete) helper functions for interacting with the database.
Separating database queries from FastAPI route handlers makes the endpoints cleaner
and easier to unit test.
"""

from typing import List, Optional
from sqlalchemy import func
from sqlalchemy.orm import Session

from app import models, schemas


def create_expense(db: Session, expense_in: schemas.ExpenseCreate) -> models.Expense:
    """Insert a new expense record into the database."""
    # Using model_dump() for Pydantic v2 compatibility (replaces .dict() from v1)
    db_expense = models.Expense(**expense_in.model_dump())
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense


def get_expenses(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
) -> List[models.Expense]:
    """Fetch a paginated list of expenses, optionally filtered by category."""
    query = db.query(models.Expense)
    if category:
        query = query.filter(models.Expense.category == category)
    return query.order_by(models.Expense.created_at.desc()).offset(skip).limit(limit).all()


def get_expense_by_id(db: Session, expense_id: int) -> Optional[models.Expense]:
    """Look up a single expense by primary key."""
    return db.query(models.Expense).filter(models.Expense.id == expense_id).first()


def delete_expense(db: Session, expense_id: int) -> bool:
    """Delete an expense by ID. Returns True if deleted, False if not found."""
    db_expense = get_expense_by_id(db, expense_id)
    if not db_expense:
        return False
    db.delete(db_expense)
    db.commit()
    return True


def get_expense_summary(db: Session) -> dict:
    """
    Calculate total count, total spend amount, and spend breakdown by category.
    Note: Performing aggregation in SQL via SQLAlchemy `func.sum` and `func.count`
    is much faster and uses less memory than loading all rows into Python!
    """
    totals = db.query(
        func.count(models.Expense.id).label("total_count"),
        func.coalesce(func.sum(models.Expense.amount), 0.0).label("total_amount"),
    ).first()

    category_rows = (
        db.query(
            models.Expense.category,
            func.coalesce(func.sum(models.Expense.amount), 0.0).label("category_total"),
        )
        .group_by(models.Expense.category)
        .all()
    )

    by_category = {row.category: round(float(row.category_total), 2) for row in category_rows}

    return {
        "total_count": int(totals.total_count or 0),
        "total_amount": round(float(totals.total_amount or 0.0), 2),
        "by_category": by_category,
        "cached": False,
    }
