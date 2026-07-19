"""Create database tables for local development."""

from backend.app.db.database import Base, engine


def init() -> None:
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init()
