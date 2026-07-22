"""
Database.database
------------------
Central SQLAlchemy setup: engine, session factory, and declarative Base.
Every ORM model in Backend/models.py inherits from `Base` defined here.

Using SQLite for the prototype (zero config). Swapping to Postgres later
only requires changing DATABASE_URL.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite file lives alongside this module -> Database/expense_system.db
DATABASE_URL = "sqlite:///./Database/expense_system.db"

# check_same_thread=False is required only for SQLite when used with
# FastAPI's threaded request handling.
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    FastAPI dependency that yields a DB session per request
    and guarantees it's closed afterwards.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
