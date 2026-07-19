from fastapi import APIRouter


router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "healthy", "service": "zoom-etf-backend"}


@router.get("/ready")
async def readiness_check() -> dict[str, str]:
    return {"status": "ready", "service": "zoom-etf-backend"}
