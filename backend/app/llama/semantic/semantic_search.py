import logging
import time
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.app.llama.semantic.elasticsearch_manager import cached_search
from backend.app.llama.semantic.llm_preprocessor import (
    InvestmentCriteria,
    extract_investment_criteria,
)


logger = logging.getLogger(__name__)
router = APIRouter(tags=["semantic-search"])


class QueryRequest(BaseModel):
    query: str = Field(min_length=2, max_length=500)


class SearchResponse(BaseModel):
    criteria: InvestmentCriteria
    results: list[dict[str, Any]]
    search_time: float


@router.post("/semantic/search", response_model=SearchResponse)
async def semantic_search(request: QueryRequest) -> SearchResponse:
    started = time.perf_counter()
    try:
        criteria = extract_investment_criteria(request.query)
        results = cached_search(criteria)
        return SearchResponse(
            criteria=criteria,
            results=results,
            search_time=time.perf_counter() - started,
        )
    except Exception as exc:
        logger.exception("Semantic search failed")
        raise HTTPException(
            status_code=503,
            detail="La recherche sémantique est temporairement indisponible.",
        ) from exc
