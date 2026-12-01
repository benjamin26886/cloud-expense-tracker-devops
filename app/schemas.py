"""
Pydantic v2 schemas for request validation and response serialization.
Keeping schemas separate from SQLAlchemy models ensures we don't accidentally
expose internal DB fields or allow mass-assignment of IDs/timestamps.
"""

from datetime import datetime
from typing import Dict, Optional
from pydantic import BaseModel, ConfigDict, Field


class ExpenseBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=120, examples=["AWS EC2 t3.micro Monthly Bill"])
    amount: float = Field(..., gt=0, description="Expense amount must be strictly positive", examples=[14.50])
    category: str = Field(..., min_length=1, max_length=50, examples=["Cloud Infrastructure"])
    description: Optional[str] = Field(None, max_length=500, examples=["Dev environment lab server"])


class ExpenseCreate(ExpenseBase):
    """Schema used when validating incoming POST /api/v1/expenses requests."""
    pass


class ExpenseResponse(ExpenseBase):
    """Schema returned to clients, including DB-generated id and created_at fields."""
    id: int
    created_at: datetime

    # Pydantic v2 syntax replacing `orm_mode = True` from Pydantic v1
    model_config = ConfigDict(from_attributes=True)


class ExpenseSummary(BaseModel):
    """Aggregated expense statistics returned by GET /api/v1/expenses/summary/stats."""
    total_count: int
    total_amount: float
    by_category: Dict[str, float]
    cached: bool = False
