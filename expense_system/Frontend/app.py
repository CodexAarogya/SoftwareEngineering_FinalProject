"""
Frontend.app
------------
Minimal Streamlit UI that talks to the FastAPI backend over HTTP.
Run with:
    streamlit run Frontend/app.py
(Make sure the backend is running first: uvicorn Backend.main:app --reload)
"""

import requests
import streamlit as st
import pandas as pd

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Expense Manager", layout="centered")


# ---------------------------------------------------------
# Session state
# ---------------------------------------------------------
if "token" not in st.session_state:
    st.session_state.token = None
if "username" not in st.session_state:
    st.session_state.username = None


def auth_headers():
    return {"Authorization": f"Bearer {st.session_state.token}"}


# ---------------------------------------------------------
# Login / Register
# ---------------------------------------------------------
def login_page():
    st.title("💰 Expense Manager — Login")

    tab_login, tab_register = st.tabs(["Login", "Register"])

    with tab_login:
        username = st.text_input("Username", key="login_user")
        password = st.text_input("Password", type="password", key="login_pass")
        if st.button("Login"):
            resp = requests.post(
                f"{API_URL}/auth/login",
                data={"username": username, "password": password},
            )
            if resp.status_code == 200:
                st.session_state.token = resp.json()["access_token"]
                st.session_state.username = username
                st.rerun()
            else:
                st.error(resp.json().get("detail", "Login failed"))

    with tab_register:
        r_username = st.text_input("Username", key="reg_user")
        r_email = st.text_input("Email", key="reg_email")
        r_fullname = st.text_input("Full Name", key="reg_fullname")
        r_password = st.text_input("Password", type="password", key="reg_pass")
        if st.button("Register"):
            resp = requests.post(
                f"{API_URL}/auth/register",
                json={
                    "username": r_username,
                    "email": r_email,
                    "full_name": r_fullname,
                    "password": r_password,
                },
            )
            if resp.status_code == 200:
                st.success("Registered! Please log in.")
            else:
                st.error(resp.json().get("detail", "Registration failed"))


# ---------------------------------------------------------
# Main app (after login)
# ---------------------------------------------------------
def main_app():
    st.sidebar.write(f"Logged in as **{st.session_state.username}**")
    if st.sidebar.button("Logout"):
        st.session_state.token = None
        st.session_state.username = None
        st.rerun()

    page = st.sidebar.radio(
        "Navigate",
        ["Add Expense", "Expenses", "Budgets", "Dashboard", "AI Assistant", "Insights"],
    )

    if page == "Add Expense":
        add_expense_page()
    elif page == "Expenses":
        expenses_page()
    elif page == "Budgets":
        budgets_page()
    elif page == "Dashboard":
        dashboard_page()
    elif page == "AI Assistant":
        ai_page()
    elif page == "Insights":
        insights_page()


def add_expense_page():
    st.header("➕ Add Expense")
    title = st.text_input("Title")
    amount = st.number_input("Amount", min_value=0.0, step=1.0)
    description = st.text_area("Description", "")
    category = st.text_input("Category (leave blank to auto-categorize)", "")

    if st.button("Add Expense"):
        payload = {"title": title, "amount": amount, "description": description}
        if category:
            payload["category"] = category
        resp = requests.post(f"{API_URL}/expenses", json=payload, headers=auth_headers())
        if resp.status_code == 200:
            e = resp.json()
            st.success(f"Added '{e['title']}' under category **{e['category']}**")
        else:
            st.error(resp.text)


def expenses_page():
    st.header("📋 Your Expenses")
    resp = requests.get(f"{API_URL}/expenses", headers=auth_headers())
    if resp.status_code == 200 and resp.json():
        df = pd.DataFrame(resp.json())
        st.dataframe(df[["date", "title", "category", "amount", "description"]])
    else:
        st.info("No expenses yet.")


def budgets_page():
    st.header("🎯 Budgets")

    col1, col2 = st.columns(2)
    with col1:
        category_name = st.text_input("Category")
    with col2:
        budget_amount = st.number_input("Budget Amount", min_value=0.0, step=1.0)

    if st.button("Set Budget"):
        resp = requests.post(
            f"{API_URL}/budgets",
            json={"category_name": category_name, "budget_amount": budget_amount},
            headers=auth_headers(),
        )
        if resp.status_code == 200:
            st.success("Budget saved.")
        else:
            st.error(resp.text)

    st.subheader("Current Budgets")
    resp = requests.get(f"{API_URL}/budgets", headers=auth_headers())
    if resp.status_code == 200 and resp.json():
        st.dataframe(pd.DataFrame(resp.json())[["category_name", "budget_amount"]])

    st.subheader("🚨 Budget Alerts")
    resp = requests.get(f"{API_URL}/budgets/alerts", headers=auth_headers())
    if resp.status_code == 200 and resp.json():
        for alert in resp.json():
            st.warning(alert["message"])
    else:
        st.info("No alerts triggered yet.")


def dashboard_page():
    st.header("📊 Monthly Dashboard")
    resp = requests.get(f"{API_URL}/dashboard/summary", headers=auth_headers())
    if resp.status_code == 200:
        data = resp.json()
        st.metric("Total Spent This Month", f"{data['total_spent']:.2f}")
        if data["by_category"]:
            df = pd.DataFrame(
                list(data["by_category"].items()), columns=["Category", "Amount"]
            ).set_index("Category")
            c1, c2 = st.columns(2)
            with c1:
                st.write("Pie Chart")
                st.plotly_chart_available = False
                st.bar_chart(df)  # bar chart (generateBarChart)
            with c2:
                st.write("Breakdown")
                st.dataframe(df)
        else:
            st.info("No expenses recorded this month yet.")


def ai_page():
    st.header("🤖 AI Assistant")
    query = st.text_input("Ask something (e.g. 'What's my forecast for next month?')")
    if st.button("Ask"):
        resp = requests.post(f"{API_URL}/ai/query", json={"query": query}, headers=auth_headers())
        if resp.status_code == 200:
            st.write(resp.json()["answer"])
        else:
            st.error(resp.text)


def insights_page():
    st.header("💡 Smart Spending Insights")
    resp = requests.get(f"{API_URL}/ai/insights", headers=auth_headers())
    if resp.status_code == 200:
        for insight in resp.json()["insights"]:
            st.info(insight)


# ---------------------------------------------------------
# Router
# ---------------------------------------------------------
if st.session_state.token is None:
    login_page()
else:
    main_app()
