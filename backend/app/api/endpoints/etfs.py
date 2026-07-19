"""ETF data endpoints."""

from fastapi import APIRouter

from backend.app.API.services.etf_data_function import get_all_etfs, get_etf_full


router = APIRouter(tags=["ETFs"])


@router.get("/etf/{ticker}/full")
async def etf_detail(ticker: str):
    return await get_etf_full(ticker)


@router.get("/etfs/full")
async def etf_list():
    return await get_all_etfs()
