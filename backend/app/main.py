"""Main FastAPI application."""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
from datetime import datetime
import os

from .config import settings
from .database import init_db, SessionLocal
from .routes import scraping_router, auth_router, jobs_router
from .schemas import HealthCheck

# Create FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description="""
    ## Advanced Web Scraping API

    A powerful and elegant web scraping API with multiple scraping strategies.

    ### Features

    * 🚀 **Multiple Scraping Methods**: HTML, Selenium, Playwright
    * 🔑 **API Key Authentication**: Secure access control
    * ⚡ **Rate Limiting**: Per-minute and per-hour limits
    * 📊 **Data Export**: JSON, CSV, XML, Excel formats
    * 🎯 **Custom Selectors**: CSS and XPath support
    * 🖼️ **Image & Link Extraction**: Automatic extraction
    * 📸 **Screenshots**: Capture page screenshots (JS scrapers)
    * 🔄 **Async Processing**: Background job queue

    ### Getting Started

    1. Create an API key: `POST /api/auth/keys`
    2. Start scraping: `POST /api/scrape`
    3. Check job status: `GET /api/jobs/{job_id}`
    4. Export data: `POST /api/jobs/{job_id}/export`

    ### Quick Start

    For simple scraping without job queue:
    ```
    GET /api/scrape/quick?url=https://example.com
    ```
    """,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(scraping_router)
app.include_router(auth_router)
app.include_router(jobs_router)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    init_db()
    print(f"🚀 {settings.API_TITLE} v{settings.API_VERSION} started")
    print(f"📚 Documentation: http://{settings.API_HOST}:{settings.API_PORT}/docs")


@app.get("/", include_in_schema=False)
async def root():
    """Serve the frontend dashboard."""
    frontend_path = os.path.join(os.path.dirname(__file__), "../../frontend/index.html")
    if os.path.exists(frontend_path):
        return FileResponse(frontend_path)
    return {
        "message": "Advanced Web Scraping API",
        "version": settings.API_VERSION,
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health", response_model=HealthCheck, tags=["Health"])
async def health_check():
    """
    Health check endpoint.

    Returns:
        Health status
    """
    return HealthCheck(
        status="healthy",
        version=settings.API_VERSION,
        timestamp=datetime.utcnow()
    )


@app.get("/stats", tags=["Statistics"])
async def get_stats():
    """
    Get API statistics.

    Returns:
        Statistics dictionary
    """
    db = SessionLocal()
    try:
        from .models import ScrapingJob, APIKey

        total_jobs = db.query(ScrapingJob).count()
        completed_jobs = db.query(ScrapingJob).filter(
            ScrapingJob.status == "completed"
        ).count()
        failed_jobs = db.query(ScrapingJob).filter(
            ScrapingJob.status == "failed"
        ).count()
        pending_jobs = db.query(ScrapingJob).filter(
            ScrapingJob.status == "pending"
        ).count()
        processing_jobs = db.query(ScrapingJob).filter(
            ScrapingJob.status == "processing"
        ).count()

        total_api_keys = db.query(APIKey).count()
        active_api_keys = db.query(APIKey).filter(APIKey.is_active == True).count()

        return {
            "jobs": {
                "total": total_jobs,
                "completed": completed_jobs,
                "failed": failed_jobs,
                "pending": pending_jobs,
                "processing": processing_jobs
            },
            "api_keys": {
                "total": total_api_keys,
                "active": active_api_keys
            }
        }
    finally:
        db.close()


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler.

    Args:
        request: HTTP request
        exc: Exception

    Returns:
        JSON error response
    """
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error": str(exc)
        }
    )


# Mount static files for frontend
frontend_dir = os.path.join(os.path.dirname(__file__), "../../frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")
