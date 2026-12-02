from fastapi import APIRouter
from app.services.analytics_service import analytics_service
from app.models.schemas import SanitationResponse

router = APIRouter(tags=["Sanitation"])

@router.get("/sanitation", response_model=SanitationResponse)
async def get_sanitation_intelligence():
    """
    Returns pure software-computed sanitation status and indicators (No IoT/Hardware sensors).
    """
    return analytics_service.get_sanitation_posture()
