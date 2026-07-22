"""
Backend.main
------------
FastAPI application entrypoint. Wires together auth, expenses, budgets,
dashboard, and AI assistant endpoints.

Run from the project root:
    uvicorn Backend.main:app --reload
"""

from datetime import date, timedelta
from typing import Optional, List

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from Database.database import Base, engine, get_db
from Backend import models, schemas, services, auth

# Create all tables on startup (fine for a prototype; use Alembic migrations in prod)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Expense Management & Budgeting System (Prototype)",
    description="Prototype backend implementing the core UML class-diagram flow.",
    version="0.1.0",
)

# Allow the Streamlit frontend (or any local client) to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# Auth routes  (User.register / User.login)
# =========================================================

@app.post("/auth/register", response_model=schemas.UserOut, tags=["Auth"])
def register(data: schemas.UserRegister, db: Session = Depends(get_db)):
    try:
        user = services.register_user(db, data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return user


@app.post("/auth/login", response_model=schemas.Token, tags=["Auth"])
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = services.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )
    token = auth.create_access_token(data={"sub": user.username})
    return schemas.Token(access_token=token)


@app.get("/auth/me", response_model=schemas.UserOut, tags=["Auth"])
def get_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user


# =========================================================
# Expense routes  (addExpense / getFilteredExpenses)
# =========================================================

@app.post("/expenses", response_model=schemas.ExpenseOut, tags=["Expenses"])
def add_expense(
    data: schemas.ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return services.add_expense(db, current_user, data)


@app.get("/expenses", response_model=List[schemas.ExpenseOut], tags=["Expenses"])
def list_expenses(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return services.get_filtered_expenses(db, current_user, start_date, end_date, category)


# =========================================================
# Budget routes  (setBudget / checkBudgetLimit -> alerts)
# =========================================================

@app.post("/budgets", response_model=schemas.BudgetOut, tags=["Budgets"])
def set_budget(
    data: schemas.BudgetCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return services.set_budget(db, current_user, data)


@app.get("/budgets", response_model=List[schemas.BudgetOut], tags=["Budgets"])
def list_budgets(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return db.query(models.Budget).filter(models.Budget.user_id == current_user.id).all()


@app.get("/budgets/alerts", response_model=List[schemas.BudgetAlertOut], tags=["Budgets"])
def list_alerts(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return services.get_alerts(db, current_user)


# =========================================================
# Dashboard routes  (getMonthlySummary)
# =========================================================

@app.get("/dashboard/summary", response_model=schemas.MonthlySummaryOut, tags=["Dashboard"])
def monthly_summary(
    month: Optional[str] = None,  # "YYYY-MM"
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return services.get_monthly_summary(db, current_user, month)


# =========================================================
# AI Assistant routes  (processUserQuery / insights)
# =========================================================

@app.post("/ai/query", response_model=schemas.AIResponse, tags=["AI Assistant"])
def ai_query(
    data: schemas.AIQuery,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    answer = services.process_user_query(db, current_user, data.query)
    return schemas.AIResponse(answer=answer)


@app.get("/ai/insights", response_model=schemas.InsightsOut, tags=["AI Assistant"])
def ai_insights(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return schemas.InsightsOut(insights=services.generate_smart_insights(db, current_user))


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "Expense Management API is running"}
