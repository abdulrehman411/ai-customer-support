"""Reply generation service for creating draft responses."""
from typing import List
from app.services.llm_service import LLMService
from app.services.triage_service import TriageService
from app.services.rag_service import RAGService
from app.models.triage import TriageResponse
from app.models.reply import ReplyRequest, ReplyResponse, Citation


class ReplyService:
    """Service for generating draft replies to customer emails."""
    
    TONE_INSTRUCTIONS = {
        "friendly": "Use a warm, conversational, and approachable tone. Be empathetic and personable.",
        "formal": "Use a professional, business-appropriate tone. Be respectful and courteous.",
        "concise": "Be brief and to the point. Avoid unnecessary words while remaining polite.",
        "empathetic": "Show understanding and compassion. Acknowledge the customer's feelings.",
        "technical": "Use precise technical language. Be clear and detailed about technical aspects."
    }
    
    def __init__(self):
        """Initialize the reply service."""
        self.llm_service = LLMService()
        self.triage_service = TriageService()
        self.rag_service = RAGService()
    
    async def generate_reply(self, request: ReplyRequest) -> ReplyResponse:
        """
        Generate a draft reply for a customer email.
        
        Args:
            request: ReplyRequest with email text and options
        
        Returns:
            ReplyResponse with draft, confidence, reasoning, and citations
        """
        # Step 1: Triage the email
        triage_result = await self.triage_service.triage(request.email_text)
        
        # Step 2: Retrieve relevant context
        citations = await self.rag_service.retrieve_for_email(
            request.email_text,
            top_k=5
        )
        
        # Step 3: Generate reply
        tone = request.tone or "friendly"
        tone_instruction = self.TONE_INSTRUCTIONS.get(tone, self.TONE_INSTRUCTIONS["friendly"])
        
        system_prompt = f"""You are a professional customer support agent. 
Generate helpful, accurate, and empathetic responses to customer inquiries.
Always base your response on the provided context and citations.
Never make up information that isn't in the citations.
Tone: {tone_instruction}"""

        # Format citations for the prompt
        citation_text = ""
        for i, citation in enumerate(citations, 1):
            citation_text += f"\n[Citation {i} - Source: {citation.source}]\n{citation.content}\n"
        
        prompt = f"""Write a professional customer support reply to the following email.

Customer Email:
{request.email_text}

Intent: {', '.join(triage_result.intent)}
Priority: {triage_result.priority}
Sentiment: {triage_result.sentiment}

Relevant Knowledge Base Information:
{citation_text}

Instructions:
- Address the customer's concern directly
- Use information from the citations above
- If the citations don't contain relevant information, acknowledge that you'll need to investigate further
- Be {tone} in tone
- Include a clear call to action if needed
- Sign off professionally

Generate the reply:"""

        try:
            draft = await self.llm_service.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=1000
            )
            
            # Calculate confidence score
            confidence = self._calculate_confidence(
                triage_result,
                citations,
                draft
            )
            
            # Generate reasoning
            reasoning = self._generate_reasoning(
                triage_result,
                citations,
                confidence
            )
            
            return ReplyResponse(
                draft=draft,
                confidence=confidence,
                reasoning=reasoning,
                citations=citations,
                intent=triage_result.intent,
                priority=triage_result.priority,
                sentiment=triage_result.sentiment
            )
            
        except Exception as e:
            # Fallback response
            return ReplyResponse(
                draft="Thank you for contacting us. We are looking into your inquiry and will get back to you shortly.",
                confidence=0.3,
                reasoning=f"Error generating reply: {str(e)}",
                citations=citations,
                intent=triage_result.intent,
                priority=triage_result.priority,
                sentiment=triage_result.sentiment
            )
    
    def _calculate_confidence(
        self,
        triage_result: TriageResponse,
        citations: List[Citation],
        draft: str
    ) -> float:
        """
        Calculate confidence score for the generated reply.
        
        Args:
            triage_result: Triage analysis results
            citations: Retrieved citations
            draft: Generated draft reply
        
        Returns:
            Confidence score (0.0 to 1.0)
        """
        # Base confidence from triage
        base_confidence = triage_result.confidence
        
        # Boost confidence if we have relevant citations
        citation_score = 0.0
        if citations:
            avg_relevance = sum(c.relevance_score for c in citations) / len(citations)
            citation_score = avg_relevance * 0.3  # Citations contribute up to 30%
        
        # Check if draft references citations (simple keyword matching)
        citation_usage = 0.0
        if citations:
            citation_keywords = set()
            for citation in citations:
                # Extract key terms from citation
                words = citation.content.lower().split()[:10]  # First 10 words
                citation_keywords.update(words)
            
            draft_words = set(draft.lower().split())
            overlap = len(citation_keywords.intersection(draft_words))
            citation_usage = min(0.2, overlap / max(len(citation_keywords), 1) * 0.2)
        
        # Combine scores
        confidence = min(1.0, base_confidence * 0.5 + citation_score + citation_usage)
        return confidence
    
    def _generate_reasoning(
        self,
        triage_result: TriageResponse,
        citations: List[Citation],
        confidence: float
    ) -> str:
        """
        Generate reasoning explanation for the reply.
        
        Args:
            triage_result: Triage analysis results
            citations: Retrieved citations
            confidence: Calculated confidence score
        
        Returns:
            Reasoning text
        """
        reasons = []
        
        if triage_result.confidence > 0.7:
            reasons.append(f"High intent clarity ({triage_result.confidence:.0%})")
        
        if citations:
            avg_relevance = sum(c.relevance_score for c in citations) / len(citations)
            if avg_relevance > 0.7:
                reasons.append(f"Strong knowledge base matches (avg relevance: {avg_relevance:.0%})")
            reasons.append(f"Found {len(citations)} relevant knowledge base articles")
        
        if confidence > 0.8:
            reasons.append("High overall confidence in response accuracy")
        elif confidence < 0.5:
            reasons.append("Lower confidence - may require human review")
        
        return "; ".join(reasons) if reasons else "Standard response generated"

