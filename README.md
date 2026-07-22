# 💰 Expense Management & Budgeting System — Prototype

A full-stack personal finance prototype: track expenses, set budgets, get
automatic overspending alerts, visualize monthly spending, and ask a
built-in AI assistant questions about your money — all running locally
with **zero external API keys**.

This project implements the core workflow of a larger UML class design
(`User`, `Expense`, `Budget`, `BudgetAlert`, `AIAssistant`,
`DashboardVisualization`, `ExpenseCategorization`, `SmartSpendingInsight`,
`NotificationService`), trimmed down to a runnable, end-to-end-tested
prototype.

---

## Table of Contents

1. [What it does](#1-what-it-does)
2. [Interface preview](#2-interface-preview)
3. [Architecture](#3-architecture)
4. [Tech stack](#4-tech-stack)
5. [Project structure](#5-project-structure)
6. [Setup & running it](#6-setup--running-it)
7. [Walkthrough: using the app](#7-walkthrough-using-the-app)
8. [API reference](#8-api-reference)
9. [Design decisions & prototype scope](#9-design-decisions--prototype-scope)
10. [Extending this prototype](#10-extending-this-prototype)
11. [Troubleshooting](#11-troubleshooting)

---

## 1. What it does

| Feature | Description |
|---|---|
| 🔐 **Accounts** | Register and log in; passwords are bcrypt-hashed, sessions use JWT |
| 🧾 **Expense tracking** | Add expenses with title, amount, description, date |
| 🏷️ **Auto-categorization** | If you don't set a category, the app guesses one (Food, Transport, Rent, etc.) from the title/description |
| 🎯 **Budgets** | Set a monthly budget per category |
| 🚨 **Automatic alerts** | The moment your spending in a category crosses 80% of its budget, an alert is generated automatically — no manual check needed |
| 📊 **Dashboard** | Monthly totals broken down by category, shown as a bar chart + table |
| 🤖 **AI Assistant** | Ask plain-English questions: *"How much did I spend on Food?"*, *"What's my forecast for next month?"*, *"Any recurring expenses?"* |
| 💡 **Smart Insights** | Auto-generated summary: top spending category, next-month forecast, recurring-expense detection, budget warnings |

---

## 2. Interface preview

> These are UI mockups generated to accurately represent the running
> Streamlit app's layout and behavior (see `docs/generate_mockups.py`).
> Run the app yourself (Section 6) to see the live version.

**Login**

![Login screen](docs/screenshots/01_login.png)

**Add Expense** — typed with no category, auto-categorized as "Food"

![Add Expense screen](docs/screenshots/02_add_expense.png)

**Expense list**

![Expenses list](docs/screenshots/03_expenses_list.png)

**Budgets & automatic alerts**

![Budgets and alerts](docs/screenshots/04_budgets_alerts.png)

**Dashboard**

![Dashboard](docs/screenshots/05_dashboard.png)

**AI Assistant**

![AI Assistant](docs/screenshots/06_ai_assistant.png)

**Smart Insights**

![Smart Insights](docs/screenshots/07_insights.png)

---

## 3. Architecture

```
┌─────────────────────┐        HTTP / JSON        ┌──────────────────────────┐
│   Frontend (UI)      │ ─────────────────────────▶ │   Backend (FastAPI)      │
│   Streamlit app       │ ◀───────────────────────── │   REST API + business    │
│   Frontend/app.py       │        JWT auth token     │   logic                  │
└─────────────────────┘                            └──────────┬───────────────┘
                                                                │  SQLAlchemy ORM
                                                                ▼
                                                     ┌──────────────────────┐
                                                     │  Database (SQLite)    │
                                                     │  Database/database.py │
                                                     └──────────────────────┘
```

**Request flow example — adding an expense:**

```
User fills form in Streamlit
        │
        ▼
POST /expenses  (JWT in Authorization header)
        │
        ▼
Backend/main.py       → routes the request
        │
        ▼
Backend/services.py   → add_expense()
        │              ├─ categorize_expense()      (if no category given)
        │              ├─ saves Expense row (Backend/models.py)
        │              └─ check_budget_limit()       → may create BudgetAlert
        │                                              → trigger_notification()
        ▼
Database/expense_system.db (SQLite)
```

Each class in the original UML diagram maps to one function (or a small
cluster of functions) in `Backend/services.py`, so the code stays easy to
trace back to the design.

---

## 4. Tech stack

| Layer | Technology | Purpose |
|---|---|---|
| Backend framework | **FastAPI** | REST API, request validation, auto-generated docs |
| ORM | **SQLAlchemy 2.0** | Maps Python classes to database tables |
| Database | **SQLite** | Zero-config local file database (swappable for Postgres) |
| Validation | **Pydantic v2** | Request/response schemas |
| Auth | **Passlib (bcrypt)** + **python-jose (JWT)** | Password hashing + session tokens |
| Frontend | **Streamlit** | Interactive UI, talks to the API over HTTP |
| Charts | **Streamlit's built-in chart components** (backed by pandas) | Dashboard visualizations |
| AI Assistant | Rule-based Python logic (`Backend/services.py`) | Works instantly, no API key required — designed to be swapped for a real LLM/LangChain agent later |

---

## 5. Project structure

```
expense_system/
├── Backend/
│   ├── main.py         # FastAPI app + all API routes
│   ├── models.py         # SQLAlchemy tables: User, Expense, Budget, BudgetAlert
│   ├── schemas.py          # Pydantic request/response contracts
│   ├── auth.py               # password hashing + JWT issuing/validation
│   └── services.py             # business logic — one function per diagram method
├── Database/
│   └── database.py       # SQLAlchemy engine/session setup
├── Frontend/
│   └── app.py               # Streamlit UI (login, expenses, budgets, dashboard, AI, insights)
├── docs/
│   ├── screenshots/            # interface preview images (this README)
│   └── generate_mockups.py       # script that generated those previews
├── requirements.txt
└── README.md
```

---

## 6. Setup & running it

### Prerequisites
- Python 3.10+

### Install

```bash
cd expense_system
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Run — two terminals needed

**Terminal 1 — Backend API:**
```bash
uvicorn Backend.main:app --reload
```
- API base URL: `http://127.0.0.1:8000`
- Interactive API docs (Swagger UI): `http://127.0.0.1:8000/docs`
- A SQLite file is auto-created at `Database/expense_system.db` on first run.

**Terminal 2 — Frontend UI:**
```bash
streamlit run Frontend/app.py
```
- Opens automatically at `http://localhost:8501`

> The frontend expects the backend to already be running at
> `http://127.0.0.1:8000` (configured in `Frontend/app.py` via `API_URL`).

---

## 7. Walkthrough: using the app

1. **Register** a new account on the Login page (Register tab), then log in.
2. **Add Expense** → e.g. title `"Starbucks coffee"`, amount `15`, leave category blank → it's auto-tagged as **Food**.
3. **Budgets** → set a Food budget of `10`. Add another Food expense (e.g. `20`) — a **Budget Alert** appears automatically once spend crosses 80% of the budget.
4. **Dashboard** → see the month's total and a per-category bar chart.
5. **AI Assistant** → ask *"How much did I spend on Food this month?"* or *"What's my forecast for next month?"*
6. **Insights** → auto-generated highlights: top category, forecast, recurring expenses, budget warnings.

This exact flow was used to test the backend end-to-end via `curl` before packaging — see Section 9 for what was verified.

---

## 8. API reference

Full interactive docs are auto-generated at `/docs` once the backend is running. Summary:

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/auth/register` | – | Create a user |
| POST | `/auth/login` | – | Get a JWT access token |
| GET  | `/auth/me` | ✅ | Get current user's profile |
| POST | `/expenses` | ✅ | Add an expense (auto-categorizes if `category` omitted) |
| GET  | `/expenses` | ✅ | List expenses, filterable by `start_date`, `end_date`, `category` |
| POST | `/budgets` | ✅ | Set/update a category's budget |
| GET  | `/budgets` | ✅ | List all budgets |
| GET  | `/budgets/alerts` | ✅ | List triggered budget alerts |
| GET  | `/dashboard/summary` | ✅ | Monthly totals by category (`?month=YYYY-MM` optional) |
| POST | `/ai/query` | ✅ | Ask the AI assistant a question (`{"query": "..."}`) |
| GET  | `/ai/insights` | ✅ | Get auto-generated smart insights |

✅ = requires `Authorization: Bearer <token>` header from `/auth/login`.

---

## 9. Design decisions & prototype scope

This is a **prototype**, scoped to prove the core loop end-to-end rather
than implement every class in the original diagram. What's in vs. out,
and why:

| Included | Rationale |
|---|---|
| Rule/keyword-based `ExpenseCategorization` | Runs instantly, no training data or API key needed; same function signature so it's a drop-in swap for an ML/LLM classifier later |
| Rule-based `AIAssistant` (no LangChain/OpenAI call) | Prototype needs to run offline / without a paid API key; logic already isolated in `process_user_query()` in `services.py` |
| `NotificationService` logs to console | Proves the trigger logic (alert created the instant a budget is crossed) without needing SMTP credentials |
| SQLite | Zero setup; same SQLAlchemy code works against Postgres by changing one connection string |

| Deliberately left out | Why it's safe to omit for now |
|---|---|
| `IssueReport` (bug-report flow) | Not part of the core expense/budget loop |
| Real email/push notifications | Alert *logic* is fully implemented and tested — only the delivery channel is stubbed |
| Real LLM-backed AI Assistant | Rule-based version answers the same question types; swapping in LangChain later doesn't require changing any other file |

**What was verified working**, via a live `curl` test run against the
running backend before packaging: register → login → add expense (auto
categorized as "Food") → set a ₹10 Food budget → add another Food expense
→ budget alert auto-triggered at 350% → dashboard summary correct →
AI query answered correctly → insights generated correctly.

---

## 10. Extending this prototype

Because each diagram class maps to an isolated function/module, these are
low-risk, contained changes:

- **Real AI**: replace the body of `process_user_query()` in
  `Backend/services.py` with a LangChain agent call — the function
  signature and all callers stay the same.
- **Real email alerts**: replace `trigger_notification()` in
  `Backend/services.py` with an `smtplib` call.
- **Postgres**: change `DATABASE_URL` in `Database/database.py`.
- **`IssueReport`**: add a new `models.py` table + a `services.py`
  function + a router in `main.py`, following the same pattern as
  `Budget`/`BudgetAlert`.

---

## 11. Troubleshooting

| Problem | Fix |
|---|---|
| `password cannot be longer than 72 bytes` on register | Known `passlib`/`bcrypt` version conflict. Pin `bcrypt==4.0.1` (already set in `requirements.txt`) |
| Frontend shows connection errors | Make sure the backend (`uvicorn Backend.main:app --reload`) is running first, on port 8000 |
| `sqlite3.OperationalError: no such table` | Delete `Database/expense_system.db` and restart the backend — tables are recreated automatically |
| Port 8000 already in use | Run `uvicorn Backend.main:app --reload --port 8001` and update `API_URL` in `Frontend/app.py` to match |
