from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import agent_router, health_router, procurement_router, supplier_router
from app.core.config import settings
from app.core.logging import configure_logging
from app.database import init_db


def create_application() -> FastAPI:
    configure_logging()

    app = FastAPI(
        title="Procurement Agent Platform",
        version="0.1.0",
        description="Agentic AI backend for procurement automation and assistance.",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allow_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health_router.router, prefix="/api")
    app.include_router(procurement_router.router, prefix="/api")
    app.include_router(supplier_router.router, prefix="/api")
    app.include_router(agent_router.router, prefix="/api")

    @app.on_event("startup")
    async def on_startup() -> None:
        await init_db()

    return app


app = create_application()

