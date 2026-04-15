import os
from pathlib import Path

from sqlmodel import Session, SQLModel, create_engine

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    f"sqlite:///{DATA_DIR / 'crm.sqlite3'}",
)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, echo=False, connect_args=connect_args)


def _migrate_sqlite_clubresearch() -> None:
    """Add columns to existing SQLite tables (create_all does not alter tables)."""
    if not DATABASE_URL.startswith("sqlite"):
        return
    from sqlalchemy import inspect, text

    insp = inspect(engine)
    if "clubresearch" not in insp.get_table_names():
        return
    existing = {c["name"] for c in insp.get_columns("clubresearch")}
    with engine.begin() as conn:
        if "contact_email" not in existing:
            conn.execute(text("ALTER TABLE clubresearch ADD COLUMN contact_email TEXT"))
        if "linkedin_url" not in existing:
            conn.execute(text("ALTER TABLE clubresearch ADD COLUMN linkedin_url TEXT"))


def init_db() -> None:
    SQLModel.metadata.create_all(engine)
    _migrate_sqlite_clubresearch()


def get_session():
    with Session(engine) as session:
        yield session
