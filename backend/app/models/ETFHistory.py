from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base

if TYPE_CHECKING:
    from backend.app.models.ETF import ETF


class ETFHistory(Base):
    __tablename__ = "etf_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    etf_id: Mapped[int] = mapped_column(
        ForeignKey("etfs.id", ondelete="CASCADE"), index=True
    )
    price: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    etf: Mapped[ETF] = relationship(back_populates="history")
