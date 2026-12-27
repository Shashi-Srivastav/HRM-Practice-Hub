import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Vercel only allows writing under /tmp, and that data is temporary.
DATA = "/tmp/" if os.getenv("VERCEL") else ""
engine = create_engine(f"sqlite:///{DATA}hrm.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    with SessionLocal() as db:
        yield db
