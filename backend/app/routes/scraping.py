"""Scraping routes."""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from datetime import datetime
import uuid

from ..database import get_db
from ..auth import optional_verify_api_key
from ..models import APIKey, ScrapingJob
from ..schemas import ScrapingRequest, ScrapingResponse, JobStatus
from ..scraper import HTMLScraper, SeleniumScraper
from ..utils.rate_limiter import rate_limiter

router = APIRouter(prefix="/api/scrape", tags=["Scraping"])


async def process_scraping_job(job_id: str, db_session):
    """
    Background task to process scraping job.

    Args:
        job_id: Job ID to process
        db_session: Database session factory
    """
    db = db_session()
    try:
        job = db.query(ScrapingJob).filter(ScrapingJob.job_id == job_id).first()
        if not job:
            return

        # Update status to processing
        job.status = JobStatus.PROCESSING.value
        job.started_at = datetime.utcnow()
        db.commit()

        # Select scraper based on type
        if job.scraper_type == "selenium":
            scraper = SeleniumScraper(
                url=job.url,
                headers=job.headers or {},
                cookies=job.cookies or {},
                proxy=job.proxy,
                timeout=30
            )
        else:  # Default to HTML scraper
            scraper = HTMLScraper(
                url=job.url,
                headers=job.headers or {},
                cookies=job.cookies or {},
                proxy=job.proxy,
                timeout=30
            )

        # Perform scraping
        result = await scraper.scrape(
            selectors=job.selectors,
            extract_images=job.extract_images,
            extract_links=job.extract_links
        )

        # Update job with results
        job.result_data = result
        job.status = JobStatus.COMPLETED.value
        job.completed_at = datetime.utcnow()
        job.duration_seconds = int((job.completed_at - job.started_at).total_seconds())

    except Exception as e:
        # Update job with error
        job.status = JobStatus.FAILED.value
        job.error_message = str(e)
        job.completed_at = datetime.utcnow()
        if job.started_at:
            job.duration_seconds = int((job.completed_at - job.started_at).total_seconds())

    finally:
        db.commit()
        db.close()


@router.post("/", response_model=ScrapingResponse, status_code=202)
async def create_scraping_job(
    request: ScrapingRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    api_key: APIKey | None = Depends(optional_verify_api_key)
):
    """
    Create a new scraping job.

    Args:
        request: Scraping request configuration
        background_tasks: FastAPI background tasks
        db: Database session
        api_key: Optional API key for authentication

    Returns:
        Scraping job response

    Raises:
        HTTPException: If rate limit exceeded
    """
    # Check rate limits
    rate_key = str(api_key.id) if api_key else "anonymous"
    limit_per_min = api_key.rate_limit_per_minute if api_key else 10
    limit_per_hour = api_key.rate_limit_per_hour if api_key else 100

    is_allowed, message = await rate_limiter.check_rate_limit(
        rate_key,
        limit_per_min,
        limit_per_hour
    )

    if not is_allowed:
        raise HTTPException(status_code=429, detail=message)

    # Create job
    job_id = str(uuid.uuid4())
    job = ScrapingJob(
        job_id=job_id,
        url=str(request.url),
        method=request.method,
        scraper_type=request.scraper_type.value,
        headers=request.headers,
        cookies=request.cookies,
        proxy=request.proxy,
        selectors=[s.dict() for s in request.selectors] if request.selectors else None,
        extract_images=request.extract_images,
        extract_links=request.extract_links,
        follow_redirects=request.follow_redirects,
        api_key_id=api_key.id if api_key else None,
        status=JobStatus.PENDING.value
    )

    db.add(job)
    db.commit()
    db.refresh(job)

    # Add background task to process job
    background_tasks.add_task(process_scraping_job, job_id, Session)

    return ScrapingResponse(
        job_id=job.job_id,
        status=JobStatus.PENDING,
        url=job.url,
        created_at=job.created_at,
        message="Scraping job created and queued for processing"
    )


@router.get("/quick", status_code=200)
async def quick_scrape(
    url: str,
    db: Session = Depends(get_db),
    api_key: APIKey | None = Depends(optional_verify_api_key)
):
    """
    Quick synchronous scraping (for simple requests).

    Args:
        url: URL to scrape
        db: Database session
        api_key: Optional API key

    Returns:
        Scraped data

    Raises:
        HTTPException: If rate limit exceeded or scraping fails
    """
    # Check rate limits
    rate_key = str(api_key.id) if api_key else "anonymous"
    limit_per_min = api_key.rate_limit_per_minute if api_key else 10
    limit_per_hour = api_key.rate_limit_per_hour if api_key else 100

    is_allowed, message = await rate_limiter.check_rate_limit(
        rate_key,
        limit_per_min,
        limit_per_hour
    )

    if not is_allowed:
        raise HTTPException(status_code=429, detail=message)

    try:
        scraper = HTMLScraper(url=url)
        result = await scraper.scrape()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scraping failed: {str(e)}")
