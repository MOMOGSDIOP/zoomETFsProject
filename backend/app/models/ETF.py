from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base


class ETF(Base):
    __tablename__ = "etfs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    symbol: Mapped[str] = mapped_column(
        String(32), unique=True, index=True, nullable=False
    )
    history: Mapped[list["ETFHistory"]] = relationship(
        back_populates="etf", cascade="all, delete-orphan"
    )


from backend.app.models.ETFHistory import ETFHistory  # noqa: E402,F401
