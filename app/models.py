"""
SQLAlchemy ORM models representing our database tables.
"""

from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, Integer, String

from app.database import Base


class Expense(Base):
    """
    Stores individual cloud or personal expense entries.
    Indexed `id` and `category` to speed up filtering and summary aggregations.
    """

    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(120), nullable=False)
    amount = Column(Float, nullable=False)
    category = Column(String(50), nullable=False, index=True)
    description = Column(String(500), nullable=True)
    # Using timezone-aware UTC timestamps so logs and DB records match AWS CloudWatch UTC time
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
