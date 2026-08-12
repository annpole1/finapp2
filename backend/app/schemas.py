from datetime import date as date_type
from typing import Optional, List

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    email: str = Field(min_length=3, max_length=64)
    username: str = Field(min_length=3, max_length=32)
    password: str = Field(min_length=6, max_length=64)


class UserOut(BaseModel):
    id: int
    email: str
    username: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class TransactionCreate(BaseModel):
    kind: str = "expense"
    category: str = "прочее"
    amount: float = Field(gt=0)
    date: Optional[date_type] = None
    description: str = ""


class TransactionOut(BaseModel):
    id: int
    user_id: int
    kind: str
    category: str
    amount: float
    date: Optional[date_type] = None
    description: str = ""

    class Config:
        from_attributes = True


class BudgetCreate(BaseModel):
    period: str = "month"
    category: Optional[str] = None
    limit_amount: float = Field(gt=0)


class BudgetOut(BudgetCreate):
    id: int

    class Config:
        from_attributes = True


class StatsOut(BaseModel):
    by_category: dict
    total_expense: float
    total_income: float
