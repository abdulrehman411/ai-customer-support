"""API endpoints for sending emails."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from typing import Optional
from app.services.email_service import EmailService

router = APIRouter(prefix="/send-email", tags=["email"])

email_service = EmailService()


class SendEmailRequest(BaseModel):
    """Request model for sending emails."""
    to_email: EmailStr
    subject: str
    body: str
    reply_to: Optional[EmailStr] = None
    is_html: bool = False


class SendEmailResponse(BaseModel):
    """Response model for sending emails."""
    success: bool
    message: str


@router.post("/", response_model=SendEmailResponse)
async def send_email(request: SendEmailRequest):
    """
    Send an email via SMTP.
    
    Args:
        request: SendEmailRequest with recipient, subject, and body
    
    Returns:
        SendEmailResponse with success status and message
    """
    if not email_service.is_configured():
        raise HTTPException(
            status_code=500,
            detail="SMTP is not configured. Please set SMTP_HOST, SMTP_USERNAME, "
                   "SMTP_PASSWORD, and SMTP_FROM_EMAIL environment variables."
        )
    
    try:
        result = await email_service.send_email(
            to_email=request.to_email,
            subject=request.subject,
            body=request.body,
            reply_to=request.reply_to,
            is_html=request.is_html
        )
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["message"])
        
        return SendEmailResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")

