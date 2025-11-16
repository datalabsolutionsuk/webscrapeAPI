"""Pydantic schemas for request/response validation."""

from pydantic import BaseModel, HttpUrl, Field, validator
from typing import Optional, Dict, List, Any
from datetime import datetime
from enum import Enum


class ScraperType(str, Enum):
    """Supported scraper types."""
    HTML = "html"
    SELENIUM = "selenium"
    PLAYWRIGHT = "playwright"


class ExportFormat(str, Enum):
    """Supported export formats."""
    JSON = "json"
    CSV = "csv"
    XML = "xml"
    XLSX = "xlsx"


class JobStatus(str, Enum):
    """Job status options."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class SelectorConfig(BaseModel):
    """Configuration for CSS/XPath selectors."""
    name: str = Field(..., description="Name for the extracted data")
    selector: str = Field(..., description="CSS selector or XPath")
    selector_type: str = Field(default="css", description="Type: css or xpath")
    attribute: Optional[str] = Field(None, description="Extract specific attribute")
    multiple: bool = Field(default=False, description="Extract multiple elements")


class ScrapingRequest(BaseModel):
    """Request schema for scraping jobs."""
    url: HttpUrl = Field(..., description="URL to scrape")
    method: str = Field(default="GET", description="HTTP method")
    scraper_type: ScraperType = Field(default=ScraperType.HTML, description="Scraper type to use")

    # Optional configurations
    headers: Optional[Dict[str, str]] = Field(None, description="Custom HTTP headers")
    cookies: Optional[Dict[str, str]] = Field(None, description="Cookies to include")
    proxy: Optional[str] = Field(None, description="Proxy URL")

    # Scraping options
    selectors: Optional[List[SelectorConfig]] = Field(None, description="CSS/XPath selectors")
    extract_images: bool = Field(default=False, description="Extract all images")
    extract_links: bool = Field(default=False, description="Extract all links")
    follow_redirects: bool = Field(default=True, description="Follow redirects")
    wait_for: Optional[str] = Field(None, description="CSS selector to wait for (JS scrapers)")
    screenshot: bool = Field(default=False, description="Take screenshot (JS scrapers)")

    @validator('method')
    def validate_method(cls, v):
        allowed = ['GET', 'POST', 'PUT', 'DELETE']
        if v.upper() not in allowed:
            raise ValueError(f"Method must be one of {allowed}")
        return v.upper()


class ScrapingResponse(BaseModel):
    """Response schema for scraping jobs."""
    job_id: str
    status: JobStatus
    url: str
    created_at: datetime
    message: str = "Job created successfully"

    class Config:
        from_attributes = True


class JobResult(BaseModel):
    """Schema for job results."""
    job_id: str
    status: JobStatus
    url: str
    scraper_type: str

    # Timing
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[int] = None

    # Results
    data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class ExportRequest(BaseModel):
    """Request schema for data export."""
    job_id: str = Field(..., description="Scraping job ID to export")
    format: ExportFormat = Field(..., description="Export format")


class ExportResponse(BaseModel):
    """Response schema for export jobs."""
    export_id: str
    job_id: str
    format: str
    download_url: str
    created_at: datetime

    class Config:
        from_attributes = True


class APIKeyCreate(BaseModel):
    """Schema for creating API keys."""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    rate_limit_per_minute: int = Field(default=60, ge=1, le=1000)
    rate_limit_per_hour: int = Field(default=1000, ge=1, le=10000)


class APIKeyResponse(BaseModel):
    """Response schema for API key."""
    id: int
    key: str
    name: str
    description: Optional[str]
    is_active: bool
    rate_limit_per_minute: int
    rate_limit_per_hour: int
    created_at: datetime

    class Config:
        from_attributes = True


class HealthCheck(BaseModel):
    """Health check response."""
    status: str = "healthy"
    version: str
    timestamp: datetime
