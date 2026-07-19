from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.app.algo.src.rating_model import ETFScoringEngine


router = APIRouter(prefix="/scoring", tags=["scoring"])


class ScoringRequest(BaseModel):
    etfs: list[dict[str, Any]] = Field(min_length=1, max_length=500)


@router.post("/analyze")
async def analyze_etfs(payload: ScoringRequest) -> dict[str, Any]:
    try:
        return ETFScoringEngine().run_full_analysis(payload.etfs)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
