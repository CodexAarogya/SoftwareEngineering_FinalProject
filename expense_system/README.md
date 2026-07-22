# Expense Management & Budgeting System — Prototype

A working prototype implementing the core flow from the UML class diagram:
**register/login → add expense (auto-categorized) → set budget → auto-alert
when over budget → view dashboard → ask the AI assistant → get smart
insights.**

## Structure

```
expense_system/
├── Backend/          # FastAPI app: models, schemas, auth, business logic, routes
│   ├── main.py        # API entrypoint / routers
│   ├── models.py       # SQLAlchemy ORM models (User, Expense, Budget, BudgetAlert)
│   ├── schemas.py       # Pydantic request/response contracts
│   ├── auth.py            # password hashing + JWT
│   └── services.py         # business logic (1 function per diagram method)
├── Database/          # SQLAlchemy engine/session setup (SQLite file created here)
├── Frontend/           # Streamlit UI that consumes the API
└── requirements.txt
```

## Setup

```bash
cd expense_system
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

**1. Start the backend** (from the project root):
```bash
uvicorn Backend.main:app --reload
```
API docs (Swagger UI) will be at: http://127.0.0.1:8000/docs

**2. Start the frontend** (in a second terminal, from the project root):
```bash
streamlit run Frontend/app.py
```
Opens at http://localhost:8501 — register a user, log in, and use the app.

## What's implemented (prototype scope)

| Diagram class | Implemented as |
|---|---|
| `User` | register/login, JWT auth, password hashing |
| `Expense` | add (with auto-category), filter by date/category |
| `ExpenseCategorization` | rule/keyword-based categorizer (swap for ML/LLM later) |
| `Budget` | set per-category budget, monthly spend check |
| `BudgetAlert` | auto-created when spend crosses 80% of budget |
| `NotificationService` | logs alert to console (swap `print` for real email/push later) |
| `DashboardVisualization` | `getMonthlySummary()` endpoint → frontend renders bar chart |
| `AIAssistant` | rule-based `processUserQuery`, `forecastNextMonthExpense`, `detectRecurringExpenses` — no external API key required |
| `SmartSpendingInsight` | `generateSmartInsights()` combining forecast + top category + budget warnings |

**Intentionally left out of this prototype** (documented, not forgotten):
`IssueReport` (bug reporting flow), real email sending, and a real
LangChain/LLM-backed `AIAssistant` — these are straightforward to add once
the core loop is validated; the `AIAssistant`/`NotificationService`
functions are already isolated in `services.py` so swapping their
internals won't touch any other code.

## Example flow (via Swagger UI or curl)

1. `POST /auth/register` → create a user
2. `POST /auth/login` → get a JWT
3. `POST /expenses` with `{"title": "Starbucks coffee", "amount": 15}` → auto-categorized as "Food"
4. `POST /budgets` with `{"category_name": "Food", "budget_amount": 10}`
5. Add another Food expense → budget exceeded → `BudgetAlert` auto-created, check `GET /budgets/alerts`
6. `GET /dashboard/summary` → totals by category
7. `POST /ai/query` with `{"query": "What's my forecast for next month?"}`
8. `GET /ai/insights` → smart insights list
