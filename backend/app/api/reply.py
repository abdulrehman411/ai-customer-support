"""API endpoints for reply generation."""
from fastapi import APIRouter
from app.services.reply_service import ReplyService
from app.models.reply import ReplyRequest, ReplyResponse

router = APIRouter(prefix="/reply", tags=["reply"])

reply_service = ReplyService()


@router.post("/", response_model=ReplyResponse)
async def generate_reply(request: ReplyRequest):
    """
    Generate a draft reply for a customer email.
    
    Args:
        request: ReplyRequest with email text and options
    
    Returns:
        ReplyResponse with draft, confidence, reasoning, citations
    """
    return await reply_service.generate_reply(request)

