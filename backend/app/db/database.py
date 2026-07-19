"""Canonical synchronous SQLAlchemy database configuration."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.core.settings import settings
from backend.app.db.base import Base

__all__ = ["Base", "SessionLocal", "engine"]


connect_args = (
    {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
)
engine = create_engine(
    settings.database_url, pool_pre_ping=True, connect_args=connect_args
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


# Register mapped models with Base.metadata.
from backend.app.models.ETF import ETF  # noqa: E402,F401
from backend.app.models.ETFHistory import ETFHistory  # noqa: E402,F401
from backend.app.models.user_model import User  # noqa: E402,F401
