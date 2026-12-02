from fastapi import APIRouter, HTTPException, Query, status
from typing import List, Dict, Any, Optional
from app.services.analytics_service import analytics_service
from app.services.storage_service import storage_service
from app.models.schemas import HistoryRecord

router = APIRouter(tags=["History"])


@router.get("/history", response_model=List[HistoryRecord])
async def get_classification_history(
    limit: int = Query(50, ge=1, le=500),
    skip: int = Query(0, ge=0),
    category: Optional[str] = Query(None, description="Filter by operational waste category"),
    search: Optional[str] = Query(None, description="Search term across class, recommendation, or item name")
):
    """
    Returns auditable history records from the unified storage ledger.
    """
    # Public global project history; no private user records are retained.
    return storage_service.list_records(
        limit=limit, skip=skip, category=category, search=search, public_only=True
    )


@router.get("/history/{record_id}", response_model=HistoryRecord)
async def get_classification_record_by_id(
    record_id: str
):
    """
    Retrieves a single historical event by its stable record identifier.
    Enforces record ownership checks to prevent unauthorized data exposure.
    """
    record = storage_service.get_record(record_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Classification event '{record_id}' not found.")

    if record.get("userId") not in (None, "", "public-citizen"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Classification event is not public.")
    return record
