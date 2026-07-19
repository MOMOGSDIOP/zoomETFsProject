"""Synchronize provider quotes into the canonical SQLAlchemy database."""

import logging
from decimal import Decimal

from sqlalchemy.orm import Session

from backend.app.models.ETF import ETF
from backend.app.models.ETFHistory import ETFHistory
from backend.app.services.yahoo import YahooFinanceAPI


logger = logging.getLogger(__name__)


class DataSync:
    def __init__(self, db: Session, provider: YahooFinanceAPI | None = None):
        self.db = db
        self.provider = provider or YahooFinanceAPI()

    async def sync_etf(self, symbol: str) -> ETFHistory:
        normalized = symbol.strip().upper()
        try:
            data = await self.provider.fetch_etf(normalized)
            etf = self.db.query(ETF).filter_by(symbol=normalized).first()
            if etf is None:
                etf = ETF(symbol=normalized)
                self.db.add(etf)
                self.db.flush()

            history = ETFHistory(etf_id=etf.id, price=Decimal(str(data["price"])))
            self.db.add(history)
            self.db.commit()
            self.db.refresh(history)
            return history
        except Exception:
            self.db.rollback()
            logger.exception("ETF synchronization failed", extra={"symbol": normalized})
            raise
