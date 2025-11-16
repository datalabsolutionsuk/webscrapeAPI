"""API routes."""

from .scraping import router as scraping_router
from .auth import router as auth_router
from .jobs import router as jobs_router

__all__ = ["scraping_router", "auth_router", "jobs_router"]
