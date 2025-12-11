"""Email service for sending emails via SMTP."""
import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from app.config import settings


class EmailService:
    """Service for sending emails via SMTP."""
    
    def __init__(self):
        """Initialize the email service."""
        self.smtp_host = settings.smtp_host
        self.smtp_port = settings.smtp_port
        self.smtp_username = settings.smtp_username
        self.smtp_password = settings.smtp_password
        self.smtp_from_email = settings.smtp_from_email
        self.smtp_from_name = settings.smtp_from_name
        self.smtp_use_tls = settings.smtp_use_tls
    
    def is_configured(self) -> bool:
        """Check if SMTP is properly configured."""
        return all([
            self.smtp_host,
            self.smtp_username,
            self.smtp_password,
            self.smtp_from_email
        ])
    
    async def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        reply_to: Optional[str] = None,
        is_html: bool = False
    ) -> dict:
        """
        Send an email via SMTP.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Email body content
            reply_to: Optional reply-to email address
            is_html: Whether the body is HTML format
        
        Returns:
            dict with success status and message
        """
        if not self.is_configured():
            raise ValueError(
                "SMTP is not configured. Please set SMTP_HOST, SMTP_USERNAME, "
                "SMTP_PASSWORD, and SMTP_FROM_EMAIL environment variables."
            )
        
        # Create message
        msg = MIMEMultipart('alternative')
        msg['From'] = f"{self.smtp_from_name} <{self.smtp_from_email}>"
        msg['To'] = to_email
        msg['Subject'] = subject
        
        if reply_to:
            msg['Reply-To'] = reply_to
        
        # Add body
        if is_html:
            msg.attach(MIMEText(body, 'html'))
        else:
            msg.attach(MIMEText(body, 'plain'))
        
        try:
            # Determine if using implicit TLS (port 465) or STARTTLS (port 587)
            # Port 465 uses implicit TLS, port 587 uses STARTTLS
            use_implicit_tls = self.smtp_port == 465
            
            # Send email
            async with aiosmtplib.SMTP(
                hostname=self.smtp_host,
                port=self.smtp_port,
                use_tls=use_implicit_tls
            ) as smtp:
                # For port 587, use STARTTLS (explicit TLS)
                # For port 465, TLS is already established (implicit TLS)
                if self.smtp_use_tls and not use_implicit_tls:
                    await smtp.starttls()
                
                await smtp.login(self.smtp_username, self.smtp_password)
                await smtp.send_message(msg)
            
            return {
                "success": True,
                "message": f"Email sent successfully to {to_email}"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Failed to send email: {str(e)}"
            }

