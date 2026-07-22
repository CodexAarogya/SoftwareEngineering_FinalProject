"""
Backend.models
--------------
SQLAlchemy ORM models. These map directly to the classes in the UML
class diagram: User, Expense, Budget, BudgetAlert.

(IssueReport / NotificationService / full AI persistence are left out of
this prototype's schema on purpose — see README "Scope" section.)
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Date, DateTime, ForeignKey
)
from sqlalchemy.orm import relationship

from Database.database import Base


class User(Base):
    """Maps to diagram class `User`."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    full_name = Column(String, nullable=False)

    # User "1" -- "*" Expense / Budget  (owns)
    expenses = relationship(
        "Expense", back_populates="owner", cascade="all, delete-orphan"
    )
    budgets = relationship(
        "Budget", back_populates="owner", cascade="all, delete-orphan"
    )


class Expense(Base):
    """Maps to diagram class `Expense`."""
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    description = Column(String, default="")
    date = Column(Date, default=datetime.utcnow, nullable=False)
    category = Column(String, nullable=False)  # filled by ExpenseCategorization if blank

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    owner = relationship("User", back_populates="expenses")


class Budget(Base):
    """Maps to diagram class `Budget`."""
    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True, index=True)
    category_name = Column(String, nullable=False)
    budget_amount = Column(Float, nullable=False)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    owner = relationship("User", back_populates="budgets")

    # Budget "1" -- "*" BudgetAlert (owns)
    alerts = relationship(
        "BudgetAlert", back_populates="budget", cascade="all, delete-orphan"
    )


class BudgetAlert(Base):
    """Maps to diagram class `BudgetAlert`."""
    __tablename__ = "budget_alerts"

    id = Column(Integer, primary_key=True, index=True)
    message = Column(String, nullable=False)
    threshold_percent = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    budget_id = Column(Integer, ForeignKey("budgets.id"), nullable=False)
    budget = relationship("Budget", back_populates="alerts")
