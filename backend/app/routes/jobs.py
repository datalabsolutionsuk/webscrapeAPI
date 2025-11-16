"""Job management routes."""

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from typing import List
import uuid

from ..database import get_db
from ..auth import optional_verify_api_key
from ..models import APIKey, ScrapingJob, ExportJob
from ..schemas import JobResult, ExportRequest, ExportResponse, JobStatus
from ..utils.export import export_data
from ..config import settings
import os

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])


@router.get("/{job_id}", response_model=JobResult)
async def get_job_status(
    job_id: str,
    db: Session = Depends(get_db),
    api_key: APIKey | None = Depends(optional_verify_api_key)
):
    """
    Get status and results of a scraping job.

    Args:
        job_id: Job ID to retrieve
        db: Database session
        api_key: Optional API key

    Returns:
        Job result with data

    Raises:
        HTTPException: If job not found
    """
    job = db.query(ScrapingJob).filter(ScrapingJob.job_id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return JobResult(
        job_id=job.job_id,
        status=JobStatus(job.status),
        url=job.url,
        scraper_type=job.scraper_type,
        created_at=job.created_at,
        started_at=job.started_at,
        completed_at=job.completed_at,
        duration_seconds=job.duration_seconds,
        data=job.result_data,
        error_message=job.error_message
    )


@router.get("/", response_model=List[JobResult])
async def list_jobs(
    limit: int = 50,
    offset: int = 0,
    status: str | None = None,
    db: Session = Depends(get_db),
    api_key: APIKey | None = Depends(optional_verify_api_key)
):
    """
    List scraping jobs.

    Args:
        limit: Maximum number of jobs to return
        offset: Offset for pagination
        status: Filter by status
        db: Database session
        api_key: Optional API key

    Returns:
        List of job results
    """
    query = db.query(ScrapingJob)

    if status:
        query = query.filter(ScrapingJob.status == status)

    if api_key:
        query = query.filter(ScrapingJob.api_key_id == api_key.id)

    jobs = query.order_by(ScrapingJob.created_at.desc()).offset(offset).limit(limit).all()

    return [
        JobResult(
            job_id=job.job_id,
            status=JobStatus(job.status),
            url=job.url,
            scraper_type=job.scraper_type,
            created_at=job.created_at,
            started_at=job.started_at,
            completed_at=job.completed_at,
            duration_seconds=job.duration_seconds,
            data=job.result_data,
            error_message=job.error_message
        )
        for job in jobs
    ]


@router.delete("/{job_id}", status_code=204)
async def delete_job(
    job_id: str,
    db: Session = Depends(get_db),
    api_key: APIKey | None = Depends(optional_verify_api_key)
):
    """
    Delete a scraping job.

    Args:
        job_id: Job ID to delete
        db: Database session
        api_key: Optional API key

    Raises:
        HTTPException: If job not found
    """
    job = db.query(ScrapingJob).filter(ScrapingJob.job_id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    db.delete(job)
    db.commit()


@router.post("/{job_id}/export", response_model=ExportResponse, status_code=201)
async def export_job_data(
    job_id: str,
    export_request: ExportRequest,
    db: Session = Depends(get_db),
    api_key: APIKey | None = Depends(optional_verify_api_key)
):
    """
    Export job data to specified format.

    Args:
        job_id: Job ID to export
        export_request: Export configuration
        db: Database session
        api_key: Optional API key

    Returns:
        Export response with download URL

    Raises:
        HTTPException: If job not found or not completed
    """
    job = db.query(ScrapingJob).filter(ScrapingJob.job_id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    if job.status != JobStatus.COMPLETED.value:
        raise HTTPException(status_code=400, detail="Job not completed yet")

    if not job.result_data:
        raise HTTPException(status_code=400, detail="No data available to export")

    # Create export job
    export_id = str(uuid.uuid4())
    file_name = f"{export_id}.{export_request.format.value}"
    file_path = os.path.join(settings.EXPORT_DIR, file_name)

    # Export data
    try:
        export_data(job.result_data, export_request.format.value, file_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")

    # Save export job
    export_job = ExportJob(
        export_id=export_id,
        scraping_job_id=job_id,
        format=export_request.format.value,
        file_path=file_path,
        status="completed"
    )

    db.add(export_job)
    db.commit()
    db.refresh(export_job)

    return ExportResponse(
        export_id=export_id,
        job_id=job_id,
        format=export_request.format.value,
        download_url=f"/api/jobs/exports/{export_id}/download",
        created_at=export_job.created_at
    )


@router.get("/exports/{export_id}/download")
async def download_export(
    export_id: str,
    db: Session = Depends(get_db)
):
    """
    Download exported file.

    Args:
        export_id: Export ID
        db: Database session

    Returns:
        File response

    Raises:
        HTTPException: If export not found
    """
    export_job = db.query(ExportJob).filter(ExportJob.export_id == export_id).first()

    if not export_job:
        raise HTTPException(status_code=404, detail="Export not found")

    if not os.path.exists(export_job.file_path):
        raise HTTPException(status_code=404, detail="Export file not found")

    # Read file and return
    with open(export_job.file_path, 'rb') as f:
        content = f.read()

    media_types = {
        "json": "application/json",
        "csv": "text/csv",
        "xml": "application/xml",
        "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    }

    return Response(
        content=content,
        media_type=media_types.get(export_job.format, "application/octet-stream"),
        headers={
            "Content-Disposition": f"attachment; filename={export_id}.{export_job.format}"
        }
    )
