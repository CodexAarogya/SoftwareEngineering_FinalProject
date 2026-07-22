"""
Backend.services
-----------------
Business logic layer. Each function here corresponds to a method on a
class in the UML diagram. Routers (Backend/main.py) stay thin and just
call into this module.

Prototype simplifications (documented, not hidden):
  * ExpenseCategorization -> keyword rule-based (swap for an ML/LLM
    classifier later; the function signature won't need to change).
  * AIAssistant           -> keyword/heuristic query handling instead of
    a real LangChain agent, so the prototype runs with zero API keys.
  * NotificationService   -> "sends" by logging to console + persisting
    a BudgetAlert row (swap `print` for smtplib/email service later).
"""

from datetime import date, datetime
from collections import defaultdict
from typing import Optional, List

from sqlalchemy.orm import Session

from Backend import models, schemas, auth


# =========================================================
# User service  (User.register / User.login)
# =========================================================

def register_user(db: Session, data: schemas.UserRegister) -> models.User:
    existing = db.query(models.User).filter(
        (models.User.username == data.username) | (models.User.email == data.email)
    ).first()
    if existing:
        raise ValueError("Username or email already registered")

    user = models.User(
        username=data.username,
        password_hash=auth.hash_password(data.password),
        email=data.email,
        full_name=data.full_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, username: str, password: str) -> Optional[models.User]:
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user or not auth.verify_password(password, user.password_hash):
        return None
    return user


# =========================================================
# ExpenseCategorization service  (categorizeExpense)
# =========================================================

# Simple keyword -> category rules. Order matters (first match wins).
CATEGORY_KEYWORDS = {
    "Food": ["restaurant", "food", "grocery", "cafe", "coffee", "lunch", "dinner"],
    "Transport": ["uber", "taxi", "bus", "fuel", "gas", "petrol", "flight", "train"],
    "Utilities": ["electricity", "water bill", "internet", "wifi", "phone bill"],
    "Entertainment": ["movie", "netflix", "spotify", "game", "concert"],
    "Health": ["pharmacy", "hospital", "doctor", "medicine", "clinic"],
    "Shopping": ["amazon", "mall", "clothes", "shoes", "store"],
    "Rent": ["rent", "lease", "landlord"],
}


def categorize_expense(title: str, description: str = "") -> str:
    """Maps to diagram method ExpenseCategorization.categorizeExpense()."""
    text = f"{title} {description}".lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in text for keyword in keywords):
            return category
    return "Miscellaneous"


# =========================================================
# Expense service  (addExpense / getFilteredExpenses)
# =========================================================

def add_expense(db: Session, user: models.User, data: schemas.ExpenseCreate) -> models.Expense:
    category = data.category or categorize_expense(data.title, data.description or "")

    expense = models.Expense(
        title=data.title,
        amount=data.amount,
        description=data.description or "",
        date=data.date or date.today(),
        category=category,
        user_id=user.id,
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)

    # After adding an expense, check whether it pushed any budget over threshold.
    check_budget_limit(db, user, category)

    return expense


def get_filtered_expenses(
    db: Session,
    user: models.User,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    category: Optional[str] = None,
) -> List[models.Expense]:
    query = db.query(models.Expense).filter(models.Expense.user_id == user.id)
    if start_date:
        query = query.filter(models.Expense.date >= start_date)
    if end_date:
        query = query.filter(models.Expense.date <= end_date)
    if category:
        query = query.filter(models.Expense.category == category)
    return query.order_by(models.Expense.date.desc()).all()


# =========================================================
# Budget service  (setBudget / checkBudgetLimit)
# =========================================================

def set_budget(db: Session, user: models.User, data: schemas.BudgetCreate) -> models.Budget:
    budget = db.query(models.Budget).filter(
        models.Budget.user_id == user.id,
        models.Budget.category_name == data.category_name,
    ).first()

    if budget:
        budget.budget_amount = data.budget_amount  # update existing
    else:
        budget = models.Budget(
            category_name=data.category_name,
            budget_amount=data.budget_amount,
            user_id=user.id,
        )
        db.add(budget)

    db.commit()
    db.refresh(budget)
    return budget


ALERT_THRESHOLD_PERCENT = 80.0  # trigger alert once spend crosses this % of budget


def check_budget_limit(db: Session, user: models.User, category: str) -> Optional[models.BudgetAlert]:
    """
    Maps to diagram method Budget.checkBudgetLimit().
    Sums this month's spend in `category` and compares to the set budget.
    If threshold crossed -> creates a BudgetAlert and "notifies" the user
    (NotificationService.triggerBudgetAlert equivalent).
    """
    budget = db.query(models.Budget).filter(
        models.Budget.user_id == user.id,
        models.Budget.category_name == category,
    ).first()
    if not budget:
        return None  # no budget set for this category -> nothing to check

    today = date.today()
    month_start = today.replace(day=1)
    spent = sum(
        e.amount for e in db.query(models.Expense).filter(
            models.Expense.user_id == user.id,
            models.Expense.category == category,
            models.Expense.date >= month_start,
        ).all()
    )

    percent_used = (spent / budget.budget_amount * 100) if budget.budget_amount > 0 else 0

    if percent_used >= ALERT_THRESHOLD_PERCENT:
        message = (
            f"Budget alert: '{category}' spending has reached "
            f"{percent_used:.0f}% of the {budget.budget_amount:.2f} budget "
            f"(spent {spent:.2f})."
        )
        alert = models.BudgetAlert(
            message=message,
            threshold_percent=percent_used,
            budget_id=budget.id,
        )
        db.add(alert)
        db.commit()
        db.refresh(alert)

        trigger_notification(user, message)  # NotificationService.triggerBudgetAlert()
        return alert

    return None


def get_alerts(db: Session, user: models.User) -> List[models.BudgetAlert]:
    return (
        db.query(models.BudgetAlert)
        .join(models.Budget)
        .filter(models.Budget.user_id == user.id)
        .order_by(models.BudgetAlert.created_at.desc())
        .all()
    )


# =========================================================
# NotificationService  (triggerBudgetAlert)
# =========================================================

def trigger_notification(user: models.User, message: str) -> None:
    """
    Prototype notification: logs to console.
    Swap this for smtplib / a push-notification provider in production;
    the BudgetAlert row is already persisted by the caller either way.
    """
    print(f"[NOTIFY -> {user.username}] {message}")


# =========================================================
# DashboardVisualization service (getMonthlySummary)
# =========================================================

def get_monthly_summary(db: Session, user: models.User, month: Optional[str] = None) -> dict:
    """
    Maps to diagram method DashboardVisualization.getMonthlySummary().
    Returns totals-by-category; the frontend turns this dict into a
    pie chart (generatePieChart) or bar chart (generateBarChart).
    `month` format: "YYYY-MM" (defaults to current month).
    """
    if month:
        year, mon = map(int, month.split("-"))
    else:
        today = date.today()
        year, mon = today.year, today.month
        month = f"{year:04d}-{mon:02d}"

    expenses = db.query(models.Expense).filter(
        models.Expense.user_id == user.id,
        models.Expense.date >= date(year, mon, 1),
    ).all()
    # keep only same month/year (simple filter; good enough for prototype)
    expenses = [e for e in expenses if e.date.year == year and e.date.month == mon]

    by_category = defaultdict(float)
    total = 0.0
    for e in expenses:
        by_category[e.category] += e.amount
        total += e.amount

    return {
        "month": month,
        "total_spent": round(total, 2),
        "by_category": {k: round(v, 2) for k, v in by_category.items()},
    }


# =========================================================
# AIAssistant service (processUserQuery / forecastNextMonthExpense /
# detectRecurringExpenses)
# =========================================================

def forecast_next_month_expense(db: Session, user: models.User) -> float:
    """
    Simple average-based forecast: average of the last 3 months' totals.
    (Placeholder for a real time-series model / LLM-driven forecast.)
    """
    expenses = db.query(models.Expense).filter(models.Expense.user_id == user.id).all()
    if not expenses:
        return 0.0

    monthly_totals = defaultdict(float)
    for e in expenses:
        key = (e.date.year, e.date.month)
        monthly_totals[key] += e.amount

    recent_months = sorted(monthly_totals.keys())[-3:]
    if not recent_months:
        return 0.0

    avg = sum(monthly_totals[m] for m in recent_months) / len(recent_months)
    return round(avg, 2)


def detect_recurring_expenses(db: Session, user: models.User) -> List[str]:
    """
    Flags (title, amount) pairs that appear in 2+ different months
    as likely recurring (e.g. subscriptions, rent).
    """
    expenses = db.query(models.Expense).filter(models.Expense.user_id == user.id).all()
    seen = defaultdict(set)  # (title, amount) -> set of (year, month)

    for e in expenses:
        seen[(e.title.lower(), e.amount)].add((e.date.year, e.date.month))

    recurring = [
        f"{title.title()} ({amount:.2f}) appears to be recurring — seen in {len(months)} different months"
        for (title, amount), months in seen.items()
        if len(months) >= 2
    ]
    return recurring


def process_user_query(db: Session, user: models.User, query: str) -> str:
    """
    Maps to diagram method AIAssistant.processUserQuery().
    Lightweight rule-based NL handler (no external API key needed for
    the prototype). Swap this function's body for a real LangChain
    agent call later -- the interface stays the same.
    """
    q = query.lower()

    if "forecast" in q or "next month" in q:
        forecast = forecast_next_month_expense(db, user)
        return f"Based on your recent spending, I estimate you'll spend about {forecast:.2f} next month."

    if "recurring" in q:
        recurring = detect_recurring_expenses(db, user)
        if not recurring:
            return "I didn't find any clearly recurring expenses yet."
        return "Recurring expenses detected: " + "; ".join(recurring)

    # "how much did I spend on <category>"
    for category in CATEGORY_KEYWORDS.keys():
        if category.lower() in q:
            summary = get_monthly_summary(db, user)
            spent = summary["by_category"].get(category, 0.0)
            return f"You've spent {spent:.2f} on {category} this month."

    if "total" in q or "how much" in q:
        summary = get_monthly_summary(db, user)
        return f"You've spent a total of {summary['total_spent']:.2f} this month."

    return (
        "I can help with: monthly totals, category spending, next month's "
        "forecast, and recurring expenses. Try asking e.g. "
        "'What's my forecast for next month?'"
    )


# =========================================================
# SmartSpendingInsight service (generateSmartInsights)
# =========================================================

def generate_smart_insights(db: Session, user: models.User) -> List[str]:
    """Maps to diagram method SmartSpendingInsight.generateSmartInsights()."""
    insights: List[str] = []

    summary = get_monthly_summary(db, user)
    if summary["by_category"]:
        top_category = max(summary["by_category"], key=summary["by_category"].get)
        insights.append(
            f"Your highest spending category this month is '{top_category}' "
            f"({summary['by_category'][top_category]:.2f})."
        )

    forecast = forecast_next_month_expense(db, user)
    if forecast:
        insights.append(f"Projected spending for next month: ~{forecast:.2f}.")

    recurring = detect_recurring_expenses(db, user)
    insights.extend(recurring)

    budgets = db.query(models.Budget).filter(models.Budget.user_id == user.id).all()
    for budget in budgets:
        spent = summary["by_category"].get(budget.category_name, 0.0)
        if budget.budget_amount > 0:
            pct = spent / budget.budget_amount * 100
            if pct >= ALERT_THRESHOLD_PERCENT:
                insights.append(
                    f"Warning: '{budget.category_name}' is at {pct:.0f}% of its budget."
                )

    if not insights:
        insights.append("Not enough data yet — add a few expenses to get personalized insights.")

    return insights
