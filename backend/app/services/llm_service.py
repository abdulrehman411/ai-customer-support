"""LLM service for generating text using Groq API."""
from typing import Optional, Dict, Any
import os
from groq import Groq
from app.config import settings


class LLMService:
    """Service for interacting with Groq LLM APIs."""
    
    def __init__(self):
        """Initialize the LLM service."""
        self.provider = settings.llm_provider
        self.model = settings.llm_model
        self.client = None
        self._initialized = False
    
    def _ensure_initialized(self):
        """Lazy initialization - only configure API when actually needed."""
        if self._initialized:
            return
        
        if self.provider == "groq":
            api_key = settings.groq_api_key or os.getenv("GROQ_API_KEY")
            if not api_key:
                raise ValueError("GROQ_API_KEY not found in environment variables. Please set it in your .env file or environment.")
            # Validate API key format (Groq keys typically start with 'gsk_')
            if not api_key.startswith('gsk_'):
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"API key doesn't match expected format (should start with 'gsk_'). Got: {api_key[:10]}...")
            self.client = Groq(api_key=api_key)
            self._initialized = True
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> str:
        """
        Generate text using the Groq LLM.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            temperature: Sampling temperature (0.0 to 2.0)
            max_tokens: Maximum tokens to generate
            **kwargs: Additional parameters
        
        Returns:
            Generated text
        """
        self._ensure_initialized()
        return await self._generate_groq(
            prompt, system_prompt, temperature, max_tokens, **kwargs
        )
    
    async def _generate_groq(
        self,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int,
        **kwargs
    ) -> str:
        """Generate text using Groq API."""
        import asyncio
        
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        try:
            # Run the synchronous Groq API call in a thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    **kwargs
                )
            )
            
            return response.choices[0].message.content
        except Exception as e:
            error_msg = str(e)
            # Provide more specific error messages
            if "401" in error_msg or "unauthorized" in error_msg.lower():
                raise Exception(f"LLM generation failed: Invalid API key. Please check your GROQ_API_KEY.")
            elif "429" in error_msg or "rate limit" in error_msg.lower():
                raise Exception(f"LLM generation failed: Rate limit exceeded. Please try again later.")
            elif "timeout" in error_msg.lower():
                raise Exception(f"LLM generation failed: Request timeout. Please try again.")
            else:
                raise Exception(f"LLM generation failed: {error_msg}")
    
    async def generate_structured(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        response_format: Optional[Dict[str, Any]] = None,
        temperature: float = 0.3,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate structured output (JSON) from LLM.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            response_format: Format specification for structured output
            temperature: Sampling temperature (default: 0.3 for consistent structured output)
            **kwargs: Additional parameters
        
        Returns:
            Parsed structured response
        """
        # Add instruction to return JSON
        json_prompt = f"{prompt}\n\nPlease respond with valid JSON only."
        
        # Remove temperature from kwargs if present to avoid conflicts
        kwargs.pop('temperature', None)
        
        response = await self.generate(
            json_prompt,
            system_prompt,
            temperature=temperature,  # Lower temperature for more consistent structured output
            **kwargs
        )
        
        # Try to parse JSON from response
        import json
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            # Remove markdown code blocks if present
            cleaned_response = response.strip()
            if cleaned_response.startswith("```json"):
                cleaned_response = cleaned_response[7:]
            elif cleaned_response.startswith("```"):
                cleaned_response = cleaned_response[3:]
            if cleaned_response.endswith("```"):
                cleaned_response = cleaned_response[:-3]
            cleaned_response = cleaned_response.strip()
            
            parsed = json.loads(cleaned_response)
            return parsed
        except json.JSONDecodeError as e:
            # Log the parsing error for debugging
            logger.error(f"Failed to parse JSON response: {str(e)}")
            logger.debug(f"Raw response (first 500 chars): {response[:500]}")
            # Try to extract JSON from the response if it's embedded in text
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except json.JSONDecodeError:
                    pass
            # If all parsing fails, raise an error with context
            raise ValueError(f"Failed to parse JSON from LLM response. Response: {response[:200]}...")
