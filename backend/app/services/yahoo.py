"""Yahoo Finance quote service with bounded retries and shared caching."""

import asyncio
import logging

import httpx

from backend.app.utils.cache import CacheUnavailableError, cache


logger = logging.getLogger(__name__)


class YahooFinanceAPI:
    BASE_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"

    def __init__(self, client: httpx.AsyncClient | None = None):
        self.client = client

    async def fetch_etf(self, symbol: str) -> dict:
        normalized = symbol.strip().upper()
        if not normalized:
            raise ValueError("symbol is required")
        cache_key = f"yahoo:{normalized}"
        try:
            cached = cache.get(cache_key)
            if cached is not None:
                return cached
        except CacheUnavailableError:
            logger.warning("Redis unavailable while reading Yahoo cache")

        last_error: Exception | None = None
        for attempt in range(3):
            try:
                data = await self._call_api(normalized)
                try:
                    cache.set(cache_key, data, expire=3600)
                except CacheUnavailableError:
                    logger.warning("Redis unavailable while writing Yahoo cache")
                return data
            except (httpx.HTTPError, ValueError, KeyError, IndexError) as exc:
                last_error = exc
                if attempt < 2:
                    await asyncio.sleep(0.1 * (2**attempt))

        raise RuntimeError(
            f"Failed to fetch {normalized} after 3 attempts"
        ) from last_error

    async def _call_api(self, symbol: str) -> dict:
        owns_client = self.client is None
        client = self.client or httpx.AsyncClient(timeout=10.0)
        try:
            response = await client.get(self.BASE_URL.format(symbol=symbol))
            response.raise_for_status()
            payload = response.json()
        finally:
            if owns_client:
                await client.aclose()

        result = payload["chart"]["result"][0]
        metadata = result["meta"]
        price = metadata.get("regularMarketPrice")
        if price is None:
            raise ValueError("Yahoo response does not contain a market price")
        return {
            "symbol": metadata.get("symbol", symbol),
            "price": float(price),
            "currency": metadata.get("currency"),
            "exchange": metadata.get("exchangeName"),
        }

    async def fetch_multiple(self, symbols: list[str]) -> list[dict]:
        return await asyncio.gather(*(self.fetch_etf(symbol) for symbol in symbols))
