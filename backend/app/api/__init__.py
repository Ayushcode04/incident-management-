from .incidents import router as incidents_router
from .health import router as health_router

__all__ = ["incidents_router", "health_router"]
