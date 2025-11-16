"""Authentication and API key management."""

from fastapi import Security, HTTPException, Depends
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session
from datetime import datetime
import secrets
import hashlib

from .database import get_db
from .models import APIKey
from .config import settings


# API Key header security
api_key_header = APIKeyHeader(name=settings.API_KEY_HEADER, auto_error=False)


def generate_api_key() -> str:
    """
    Generate a secure API key.

    Returns:
        str: Generated API key
    """
    return secrets.token_urlsafe(32)


def hash_api_key(key: str) -> str:
    """
    Hash an API key for storage.

    Args:
        key: API key to hash

    Returns:
        str: Hashed API key
    """
    return hashlib.sha256(key.encode()).hexdigest()


def create_api_key(
    db: Session,
    name: str,
    description: str = None,
    rate_limit_per_minute: int = 60,
    rate_limit_per_hour: int = 1000
) -> tuple[APIKey, str]:
    """
    Create a new API key.

    Args:
        db: Database session
        name: Name for the API key
        description: Optional description
        rate_limit_per_minute: Rate limit per minute
        rate_limit_per_hour: Rate limit per hour

    Returns:
        tuple: (APIKey object, plain text key)
    """
    plain_key = generate_api_key()
    hashed_key = hash_api_key(plain_key)

    api_key = APIKey(
        key=hashed_key,
        name=name,
        description=description,
        rate_limit_per_minute=rate_limit_per_minute,
        rate_limit_per_hour=rate_limit_per_hour
    )

    db.add(api_key)
    db.commit()
    db.refresh(api_key)

    return api_key, plain_key


def verify_api_key(
    api_key: str = Security(api_key_header),
    db: Session = Depends(get_db)
) -> APIKey:
    """
    Verify API key and return the associated APIKey object.

    Args:
        api_key: API key from header
        db: Database session

    Returns:
        APIKey: The API key object

    Raises:
        HTTPException: If API key is invalid or inactive
    """
    if not api_key:
        raise HTTPException(
            status_code=401,
            detail="API key is required"
        )

    hashed_key = hash_api_key(api_key)
    db_api_key = db.query(APIKey).filter(APIKey.key == hashed_key).first()

    if not db_api_key:
        raise HTTPException(
            status_code=401,
            detail="Invalid API key"
        )

    if not db_api_key.is_active:
        raise HTTPException(
            status_code=401,
            detail="API key is inactive"
        )

    # Update last used timestamp
    db_api_key.last_used_at = datetime.utcnow()
    db.commit()

    return db_api_key


def optional_verify_api_key(
    api_key: str = Security(api_key_header),
    db: Session = Depends(get_db)
) -> APIKey | None:
    """
    Optionally verify API key (allows anonymous access).

    Args:
        api_key: API key from header
        db: Database session

    Returns:
        APIKey or None: The API key object or None if no key provided
    """
    if not api_key:
        return None

    try:
        return verify_api_key(api_key, db)
    except HTTPException:
        return None
