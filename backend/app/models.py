"""Database models for the API."""

from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class APIKey(Base):
    """API Key model for authentication."""

    __tablename__ = "api_keys"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    rate_limit_per_minute = Column(Integer, default=60)
    rate_limit_per_hour = Column(Integer, default=1000)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_used_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<APIKey {self.name}>"


class ScrapingJob(Base):
    """Scraping job model."""

    __tablename__ = "scraping_jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(36), unique=True, index=True, nullable=False)
    url = Column(Text, nullable=False)
    method = Column(String(20), default="GET")
    scraper_type = Column(String(50), default="html")  # html, selenium, playwright
    status = Column(String(20), default="pending")  # pending, processing, completed, failed

    # Request configuration
    headers = Column(JSON, nullable=True)
    cookies = Column(JSON, nullable=True)
    proxy = Column(String(255), nullable=True)

    # Scraping configuration
    selectors = Column(JSON, nullable=True)
    extract_images = Column(Boolean, default=False)
    extract_links = Column(Boolean, default=False)
    follow_redirects = Column(Boolean, default=True)

    # Results
    result_data = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)

    # Metadata
    api_key_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, nullable=True)

    def __repr__(self):
        return f"<ScrapingJob {self.job_id} - {self.status}>"


class ExportJob(Base):
    """Export job model for data exports."""

    __tablename__ = "export_jobs"

    id = Column(Integer, primary_key=True, index=True)
    export_id = Column(String(36), unique=True, index=True, nullable=False)
    scraping_job_id = Column(String(36), nullable=False)
    format = Column(String(10), nullable=False)  # json, csv, xml, xlsx
    file_path = Column(String(255), nullable=True)
    status = Column(String(20), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<ExportJob {self.export_id} - {self.format}>"
