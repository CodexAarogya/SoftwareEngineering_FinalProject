"""
Backend.schemas
----------------
Pydantic models used for request validation and response serialization.
Kept separate from the ORM models (Backend/models.py) so the API contract
can evolve independently of the DB schema.
"""

from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, ConfigDict


# ---------- User ----------

class UserRegister(BaseModel):
    username: str
    password: str
    email: EmailStr
    full_name: str


class UserLogin(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    email: str
    full_name: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Expense ----------

class ExpenseCreate(BaseModel):
    title: str
    amount: float
    description: Optional[str] = ""
    date: Optional[date] = None
    category: Optional[str] = None  # if omitted -> auto-categorized


class ExpenseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    amount: float
    description: str
    date: date
    category: str


# ---------- Budget ----------

class BudgetCreate(BaseModel):
    category_name: str
    budget_amount: float


class BudgetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    category_name: str
    budget_amount: float


class BudgetAlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    message: str
    threshold_percent: float
    created_at: datetime


# ---------- Dashboard / AI ----------

class MonthlySummaryOut(BaseModel):
    month: str
    total_spent: float
    by_category: dict  # {category: total} -> frontend turns this into pie/bar chart


class AIQuery(BaseModel):
    query: str


class AIResponse(BaseModel):
    answer: str


class InsightsOut(BaseModel):
    insights: List[str]
