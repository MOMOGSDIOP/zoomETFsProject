"""ZoomETF FastAPI application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from backend.app.API.main import router as api_router
from backend.app.core.settings import settings


def create_app() -> FastAPI:
    settings.validate_production()
    application = FastAPI(title="ZoomETF API", version="1.0.0")
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )
    application.include_router(api_router)
    Instrumentator().instrument(application).expose(
        application, include_in_schema=False
    )
    return application


app = create_app()
