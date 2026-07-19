"""ETF data retrieval with Redis caching."""

import csv
import logging
from pathlib import Path

from fastapi import HTTPException

from backend.app.API.utils.alpha_vintage import fetch_enriched_etf_data
from backend.app.core.settings import settings
from backend.app.utils.cache import CacheUnavailableError, cache


logger = logging.getLogger(__name__)
ETF_LIST_PATH = Path(__file__).resolve().parent.parent / "data" / "etf_list.csv"
CACHE_TTL_SECONDS = 900


async def get_etf_full(ticker: str) -> dict:
    symbol = ticker.strip().upper()
    if not symbol or len(symbol) > 20:
        raise HTTPException(status_code=422, detail="Symbole ETF invalide")

    cache_key = f"etf:{symbol.lower()}"
    try:
        cached = cache.get(cache_key)
        if cached is not None:
            return cached
    except CacheUnavailableError:
        logger.warning("Redis unavailable while reading ETF cache")

    if not settings.alpha_vantage_key:
        raise HTTPException(
            status_code=503, detail="Service de données ETF non configuré"
        )

    try:
        data = await fetch_enriched_etf_data(settings.alpha_vantage_key, symbol)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("ETF provider request failed", extra={"symbol": symbol})
        raise HTTPException(
            status_code=502, detail="Fournisseur de données indisponible"
        ) from exc

    try:
        cache.set(cache_key, data, expire=CACHE_TTL_SECONDS)
    except CacheUnavailableError:
        logger.warning("Redis unavailable while writing ETF cache")
    return data


async def get_all_etfs() -> list[dict]:
    if not ETF_LIST_PATH.exists():
        raise HTTPException(status_code=500, detail="Liste ETF indisponible")

    with ETF_LIST_PATH.open(newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        if not reader.fieldnames or "symbol" not in reader.fieldnames:
            raise HTTPException(status_code=500, detail="Format de liste ETF invalide")
        symbols = [
            row["symbol"].strip() for row in reader if row.get("symbol", "").strip()
        ]

    results: list[dict] = []
    for symbol in symbols:
        try:
            results.append(await get_etf_full(symbol))
        except HTTPException as exc:
            logger.warning("Skipping ETF %s: %s", symbol, exc.detail)
    return results
