import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./exam_portal.db")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def apply_startup_migrations():
    if not DATABASE_URL.startswith("sqlite"):
        return
    with engine.begin() as connection:
        def add_column(table, column, definition):
            existing = {row[1] for row in connection.execute(text(f"PRAGMA table_info({table})"))}
            if column not in existing:
                connection.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {definition}"))
        add_column("questions", "week_key", "VARCHAR(20)")
        add_column("attempts", "week_key", "VARCHAR(20)")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
