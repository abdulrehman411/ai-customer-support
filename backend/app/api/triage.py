"""API endpoints for triage operations."""
from fastapi import APIRouter
from app.services.triage_service import TriageService
from app.models.triage import TriageRequest, TriageResponse

router = APIRouter(prefix="/triage", tags=["triage"])

triage_service = TriageService()


@router.post("/", response_model=TriageResponse)
async def triage_email(request: TriageRequest):
    """
    Analyze and triage a customer support email.
    
    Args:
        request: TriageRequest with email text
    
    Returns:
        TriageResponse with intent, priority, sentiment, etc.
    """
    return await triage_service.triage(request.email_text)

