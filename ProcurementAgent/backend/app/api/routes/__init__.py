from app.api.routes import agent as agent_router
from app.api.routes import health as health_router
from app.api.routes import procurement as procurement_router
from app.api.routes import suppliers as supplier_router

__all__ = [
    "agent_router",
    "health_router",
    "procurement_router",
    "supplier_router",
]

