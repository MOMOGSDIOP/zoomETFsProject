import os

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["SECRET_KEY"] = "test-secret-key-that-is-longer-than-thirty-two-characters"
os.environ["REDIS_URL"] = "redis://localhost:6379/15"
os.environ["ENVIRONMENT"] = "test"

from collections.abc import Generator
from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.API.endpoints import auth as auth_endpoints
from backend.app.db.base import Base
from backend.app.main import app
from backend.app.services.user_service import get_db


class MemoryCache:
    def __init__(self):
        self.values: dict[str, object] = {}

    def set(self, key, value, expire=None, ttl=None):
        self.values[key] = value

    def get(self, key):
        return self.values.get(key)

    def delete(self, key):
        self.values.pop(key, None)

    def ping(self):
        return True


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    with session_factory() as session:
        yield session
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def memory_cache(monkeypatch) -> MemoryCache:
    fake = MemoryCache()
    monkeypatch.setattr(auth_endpoints, "cache", fake)
    return fake


@pytest.fixture
def client(db_session, memory_cache, monkeypatch) -> Generator[TestClient, None, None]:
    def override_db():
        yield db_session

    app.dependency_overrides[get_db] = override_db
    monkeypatch.setattr(auth_endpoints, "generate_code", lambda length=6: "123456")
    monkeypatch.setattr(auth_endpoints, "send_email_with_code", AsyncMock())
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
