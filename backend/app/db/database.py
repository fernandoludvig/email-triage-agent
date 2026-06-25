"""Conexão e sessão do SQLAlchemy (SQLite local para desenvolvimento)."""

from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# backend/email_agent.db
BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "email_agent.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # necessário p/ SQLite + FastAPI
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def init_db() -> None:
    """Cria as tabelas no banco (idempotente)."""
    # Importa os modelos para registrá-los no metadata antes de criar as tabelas.
    from app.models import email_model  # noqa: F401

    Base.metadata.create_all(bind=engine)


def get_session():
    """Retorna uma nova sessão do banco."""
    return SessionLocal()
