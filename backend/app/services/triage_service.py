"""Triage service for intent classification, priority scoring, and sentiment analysis."""
from typing import Dict, List
import logging
from app.services.llm_service import LLMService
from app.models.triage import TriageResponse

logger = logging.getLogger(__name__)


class TriageService:
    """Service for triaging customer support emails."""
    
    INTENT_CATEGORIES = [
        "Billing Problem",
        "Refund Request",
        "Bug/Technical Issue",
        "Feature Request",
        "How-To / Guidance",
        "Account Access",
        "Urgent Security Issue"
    ]
    
    PRIORITY_LEVELS = ["Low", "Medium", "High", "Critical"]
    
    SENTIMENT_LEVELS = ["Positive", "Neutral", "Negative"]
    
    def __init__(self):
        """Initialize the triage service."""
        self.llm_service = LLMService()
    
    async def triage(self, email_text: str) -> TriageResponse:
        """
        Perform triage analysis on an email.
        
        Args:
            email_text: The email content to analyze
        
        Returns:
            TriageResponse with intent, priority, sentiment, etc.
        """
        system_prompt = """You are an expert customer support triage system. 
Analyze customer emails and classify them accurately. Always respond with valid JSON."""

        prompt = f"""Analyze the following customer support email and provide a triage analysis.

Email:
{email_text}

Please provide a JSON response with the following structure:
{{
    "intent": ["list", "of", "intent", "categories"],
    "priority": "Low|Medium|High|Critical",
    "sentiment": "Positive|Neutral|Negative",
    "keywords": ["keyword1", "keyword2", "keyword3"],
    "summary": "Brief summary of the email",
    "confidence": 0.0-1.0
}}

Intent categories to choose from: {', '.join(self.INTENT_CATEGORIES)}
Priority levels: {', '.join(self.PRIORITY_LEVELS)}
Sentiment levels: {', '.join(self.SENTIMENT_LEVELS)}

Extract 3-5 most relevant keywords from the email.
Provide a confidence score (0.0 to 1.0) based on how clear the intent is."""

        try:
            response = await self.llm_service.generate_structured(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.3
            )
            
            # Validate and format response
            intent = response.get("intent", [])
            if isinstance(intent, str):
                intent = [intent]
            
            priority = response.get("priority", "Medium")
            if priority not in self.PRIORITY_LEVELS:
                priority = "Medium"
            
            sentiment = response.get("sentiment", "Neutral")
            if sentiment not in self.SENTIMENT_LEVELS:
                sentiment = "Neutral"
            
            keywords = response.get("keywords", [])
            if isinstance(keywords, str):
                keywords = [keywords]
            
            summary = response.get("summary", "")
            confidence = float(response.get("confidence", 0.5))
            
            return TriageResponse(
                intent=intent,
                priority=priority,
                sentiment=sentiment,
                keywords=keywords,
                summary=summary,
                confidence=confidence
            )
            
        except ValueError as e:
            # Configuration errors (e.g., missing API key)
            error_msg = str(e)
            logger.error(f"Configuration error during triage analysis: {error_msg}", exc_info=True)
            if "API_KEY" in error_msg or "api_key" in error_msg.lower():
                summary_msg = "Unable to analyze email: API key not configured. Please check your GROQ_API_KEY environment variable."
            else:
                summary_msg = f"Unable to analyze email: {error_msg}"
            return TriageResponse(
                intent=["How-To / Guidance"],
                priority="Medium",
                sentiment="Neutral",
                keywords=[],
                summary=summary_msg,
                confidence=0.0
            )
        except Exception as e:
            # Log the actual error for debugging
            error_msg = str(e)
            logger.error(f"Error during triage analysis: {error_msg}", exc_info=True)
            # Provide user-friendly error message
            if "LLM generation failed" in error_msg:
                summary_msg = "Unable to analyze email: Failed to connect to AI service. Please check your API configuration and network connection."
            elif "timeout" in error_msg.lower():
                summary_msg = "Unable to analyze email: Request timed out. Please try again."
            else:
                summary_msg = "Unable to analyze email: An unexpected error occurred. Please check the backend logs for details."
            # Fallback to basic analysis
            return TriageResponse(
                intent=["How-To / Guidance"],
                priority="Medium",
                sentiment="Neutral",
                keywords=[],
                summary=summary_msg,
                confidence=0.0
            )

