"""Authentication routes."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..auth import create_api_key, verify_api_key
from ..models import APIKey
from ..schemas import APIKeyCreate, APIKeyResponse

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/keys", response_model=dict, status_code=201)
async def create_new_api_key(
    key_data: APIKeyCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new API key.

    Args:
        key_data: API key configuration
        db: Database session

    Returns:
        Dictionary with API key details and the plain key
    """
    api_key_obj, plain_key = create_api_key(
        db=db,
        name=key_data.name,
        description=key_data.description,
        rate_limit_per_minute=key_data.rate_limit_per_minute,
        rate_limit_per_hour=key_data.rate_limit_per_hour
    )

    return {
        "id": api_key_obj.id,
        "key": plain_key,
        "name": api_key_obj.name,
        "description": api_key_obj.description,
        "rate_limit_per_minute": api_key_obj.rate_limit_per_minute,
        "rate_limit_per_hour": api_key_obj.rate_limit_per_hour,
        "created_at": api_key_obj.created_at,
        "message": "API key created successfully. Save this key - it won't be shown again!"
    }


@router.get("/keys", response_model=list[APIKeyResponse])
async def list_api_keys(
    db: Session = Depends(get_db),
    api_key: APIKey = Depends(verify_api_key)
):
    """
    List all API keys (requires authentication).

    Args:
        db: Database session
        api_key: Authenticated API key

    Returns:
        List of API keys (hashed)
    """
    keys = db.query(APIKey).all()
    return keys


@router.delete("/keys/{key_id}", status_code=204)
async def delete_api_key(
    key_id: int,
    db: Session = Depends(get_db),
    api_key: APIKey = Depends(verify_api_key)
):
    """
    Delete an API key.

    Args:
        key_id: ID of the key to delete
        db: Database session
        api_key: Authenticated API key

    Raises:
        HTTPException: If key not found
    """
    key_to_delete = db.query(APIKey).filter(APIKey.id == key_id).first()

    if not key_to_delete:
        raise HTTPException(status_code=404, detail="API key not found")

    db.delete(key_to_delete)
    db.commit()


@router.patch("/keys/{key_id}/toggle", response_model=APIKeyResponse)
async def toggle_api_key(
    key_id: int,
    db: Session = Depends(get_db),
    api_key: APIKey = Depends(verify_api_key)
):
    """
    Toggle API key active status.

    Args:
        key_id: ID of the key to toggle
        db: Database session
        api_key: Authenticated API key

    Returns:
        Updated API key

    Raises:
        HTTPException: If key not found
    """
    key_to_toggle = db.query(APIKey).filter(APIKey.id == key_id).first()

    if not key_to_toggle:
        raise HTTPException(status_code=404, detail="API key not found")

    key_to_toggle.is_active = not key_to_toggle.is_active
    db.commit()
    db.refresh(key_to_toggle)

    return key_to_toggle
