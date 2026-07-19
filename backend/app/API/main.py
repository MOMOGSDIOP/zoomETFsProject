"""Top-level API router composition."""

from fastapi import APIRouter

from backend.app.API.core.health import router as health_router
from backend.app.API.endpoints.auth import router as auth_router
from backend.app.API.endpoints.etfs import router as etf_router
from backend.app.API.endpoints.scoring import router as scoring_router
from backend.app.llama.semantic.semantic_search import router as semantic_router


router = APIRouter()
router.include_router(health_router)
router.include_router(auth_router)
router.include_router(etf_router)
router.include_router(scoring_router)
router.include_router(semantic_router)
