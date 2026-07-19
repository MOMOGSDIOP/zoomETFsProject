from collections.abc import Generator

from sqlalchemy.orm import Session

from backend.app.db.database import SessionLocal
from backend.app.models.user_model import User


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email.lower()).first()


def create_user(db: Session, email: str, hashed_password: str) -> User:
    user = User(email=email.lower(), hashed_password=hashed_password, is_verified=True)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user_password(db: Session, email: str, new_password: str) -> User:
    user = get_user_by_email(db, email)
    if user is None:
        raise ValueError("User not found")
    user.hashed_password = new_password
    user.is_verified = True
    db.commit()
    db.refresh(user)
    return user
