"""
LLM Service for Wedding Card Data Extraction

This service integrates with OpenAI's API to extract structured wedding card data
from natural language prompts.
"""

import json
import logging
import time
from typing import Dict, Any, Optional, List
from datetime import datetime
from openai import OpenAI, OpenAIError, APITimeoutError, RateLimitError, APIConnectionError
from app.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants for retry logic
MAX_RETRIES = 3
INITIAL_RETRY_DELAY = 1  # seconds
MAX_RETRY_DELAY = 10  # seconds
REQUEST_TIMEOUT = 30  # seconds


class LLMService:
    """Service for interacting with OpenAI LLM to extract wedding card data."""
    
    def __init__(self):
        """Initialize the OpenAI client with timeout configuration."""
        if not settings.OPENAI_API_KEY:
            logger.warning("OPENAI_API_KEY not configured")
            self.client = None
        else:
            # Support OpenAI-compatible APIs like DeepSeek
            client_kwargs = {
                "api_key": settings.OPENAI_API_KEY,
                "timeout": REQUEST_TIMEOUT
            }
            
            # Add base_url if configured (for DeepSeek, etc.)
            if settings.OPENAI_BASE_URL:
                client_kwargs["base_url"] = settings.OPENAI_BASE_URL
                logger.info(f"Using custom API base URL: {settings.OPENAI_BASE_URL}")
            
            self.client = OpenAI(**client_kwargs)
            logger.info(f"OpenAI client initialized with base_url: {self.client.base_url}")
        
        self.model = settings.LLM_MODEL
        self.system_prompt = self._build_system_prompt()
    
    def _build_system_prompt(self) -> str:
        """
        Build the system prompt for wedding card data extraction.
        
        Returns:
            str: The system prompt instructing the LLM on data extraction
        """
        return """You are an AI assistant helping users create wedding invitation cards. 
Extract structured information from user prompts and return it in JSON format.

Required fields:
- groom_name: string (minimum 2 characters)
- bride_name: string (minimum 2 characters)
- wedding_date: ISO8601 datetime string (must be in the future)
- wedding_time: string (e.g., "2:00 PM", "14:00")
- venue: string (name of the venue)
- location: string (full address or location description)

Optional fields:
- theme: string (options: "gold-white", "floral", "minimalist", "elegant", "traditional")
- enable_rsvp: boolean (default: true)
- enable_countdown: boolean (default: true)
- enable_doa: boolean (default: false)
- enable_wishes: boolean (default: true)
- enable_schedule: boolean (default: false)
- doa_text: string (Islamic prayer text if enable_doa is true)
- google_maps_url: string (Google Maps link for the venue)
- schedule: array of objects with {event_name, event_time, event_description, display_order}

Response format:
{
  "extracted_data": {
    // Include all fields that were successfully extracted
  },
  "clarification_needed": boolean,
  "clarification_question": string or null,
  "confidence": float between 0.0 and 1.0,
  "missing_required_fields": array of field names
}

Rules:
1. If information is missing or ambiguous, set clarification_needed to true and provide a specific question
2. Always be culturally sensitive, especially for Islamic wedding traditions
3. Parse dates flexibly (e.g., "next month", "December 25", "25/12/2025")
4. Convert all dates to ISO8601 format
5. If a date is in the past, ask for clarification
6. Set confidence based on how certain you are about the extracted information
7. Only include fields in extracted_data that you found in the user's prompt
8. List any required fields that are missing in missing_required_fields array

Examples:
User: "Create a wedding card for Ahmad and Siti on December 25, 2025, at Dewan Serbaguna"
Response: {
  "extracted_data": {
    "groom_name": "Ahmad",
    "bride_name": "Siti",
    "wedding_date": "2025-12-25T00:00:00Z",
    "venue": "Dewan Serbaguna"
  },
  "clarification_needed": true,
  "clarification_question": "What is the full address or location of Dewan Serbaguna? Also, what time is the wedding?",
  "confidence": 0.85,
  "missing_required_fields": ["location", "wedding_time"]
}

User: "Add RSVP and countdown to my card"
Response: {
  "extracted_data": {
    "enable_rsvp": true,
    "enable_countdown": true
  },
  "clarification_needed": false,
  "clarification_question": null,
  "confidence": 1.0,
  "missing_required_fields": []
}
"""
    
    def extract_wedding_data(
        self,
        prompt: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        existing_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Extract wedding card data from a natural language prompt with retry logic.
        
        Args:
            prompt: User's natural language input
            conversation_history: Previous messages in the conversation
            existing_data: Previously extracted data to merge with new extractions
            
        Returns:
            Dict containing extracted_data, clarification_needed, clarification_question, and confidence
            
        Raises:
            ValueError: If OpenAI API key is not configured
            OpenAIError: If the API call fails after all retries
        """
        if not self.client:
            raise ValueError("OpenAI API key not configured. Please set OPENAI_API_KEY in environment variables.")
        
        # Log the request with timestamp
        request_id = f"{int(time.time() * 1000)}"
        logger.info(f"[{request_id}] Starting LLM extraction for prompt: {prompt[:100]}...")
        
        # Build messages for the API call
        messages = [{"role": "system", "content": self.system_prompt}]
        
        # Add conversation history if provided
        if conversation_history:
            messages.extend(conversation_history)
            logger.info(f"[{request_id}] Including {len(conversation_history)} previous messages")
        
        # Add context about existing data if available
        if existing_data:
            context_message = f"Previously extracted data: {json.dumps(existing_data, default=str)}"
            messages.append({"role": "system", "content": context_message})
            logger.info(f"[{request_id}] Merging with existing data: {list(existing_data.keys())}")
        
        # Add the current user prompt
        messages.append({"role": "user", "content": prompt})
        
        # Retry logic with exponential backoff
        last_exception = None
        retry_delay = INITIAL_RETRY_DELAY
        
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                logger.info(f"[{request_id}] Attempt {attempt}/{MAX_RETRIES}: Calling OpenAI API...")
                start_time = time.time()
                
                # Call OpenAI API (or compatible API like DeepSeek)
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.3,  # Lower temperature for more consistent extraction
                    max_tokens=1000,
                    response_format={"type": "json_object"}
                )
                
                elapsed_time = time.time() - start_time
                logger.info(f"[{request_id}] Received response from OpenAI in {elapsed_time:.2f}s")
                
                # Extract the response content
                content = response.choices[0].message.content
                
                # Log token usage
                if hasattr(response, 'usage'):
                    logger.info(f"[{request_id}] Token usage - Prompt: {response.usage.prompt_tokens}, "
                              f"Completion: {response.usage.completion_tokens}, "
                              f"Total: {response.usage.total_tokens}")
                
                # Parse the JSON response
                result = json.loads(content)
                
                # Merge with existing data if provided
                if existing_data and "extracted_data" in result:
                    merged_data = {**existing_data, **result["extracted_data"]}
                    result["extracted_data"] = merged_data
                
                # Validate and clean the extracted data
                result = self._validate_extracted_data(result)
                
                # Log the extraction result
                logger.info(f"[{request_id}] Extraction successful - Confidence: {result.get('confidence', 0):.2f}")
                if result.get('clarification_needed'):
                    logger.info(f"[{request_id}] Clarification needed: {result.get('clarification_question')}")
                
                # Log extracted fields
                extracted_fields = list(result.get('extracted_data', {}).keys())
                logger.info(f"[{request_id}] Extracted fields: {extracted_fields}")
                
                return result
                
            except json.JSONDecodeError as e:
                logger.error(f"[{request_id}] Failed to parse LLM response as JSON: {e}")
                # Don't retry for JSON parsing errors, return a fallback response
                return {
                    "extracted_data": existing_data or {},
                    "clarification_needed": True,
                    "clarification_question": "I had trouble understanding that. Could you please rephrase your request?",
                    "confidence": 0.0,
                    "missing_required_fields": ["groom_name", "bride_name", "wedding_date", "wedding_time", "venue", "location"]
                }
            
            except APITimeoutError as e:
                last_exception = e
                logger.warning(f"[{request_id}] Attempt {attempt}/{MAX_RETRIES} timed out after {REQUEST_TIMEOUT}s: {e}")
                
                if attempt < MAX_RETRIES:
                    logger.info(f"[{request_id}] Retrying in {retry_delay}s...")
                    time.sleep(retry_delay)
                    retry_delay = min(retry_delay * 2, MAX_RETRY_DELAY)  # Exponential backoff
                else:
                    logger.error(f"[{request_id}] All retry attempts exhausted due to timeout")
                    raise OpenAIError(f"Request timed out after {MAX_RETRIES} attempts. Please try again.")
            
            except RateLimitError as e:
                last_exception = e
                logger.warning(f"[{request_id}] Attempt {attempt}/{MAX_RETRIES} hit rate limit: {e}")
                
                if attempt < MAX_RETRIES:
                    # For rate limits, use a longer delay
                    rate_limit_delay = retry_delay * 2
                    logger.info(f"[{request_id}] Rate limited. Retrying in {rate_limit_delay}s...")
                    time.sleep(rate_limit_delay)
                    retry_delay = min(retry_delay * 2, MAX_RETRY_DELAY)
                else:
                    logger.error(f"[{request_id}] All retry attempts exhausted due to rate limiting")
                    raise OpenAIError("Rate limit exceeded. Please try again in a few moments.")
            
            except APIConnectionError as e:
                last_exception = e
                logger.warning(f"[{request_id}] Attempt {attempt}/{MAX_RETRIES} connection error: {e}")
                
                if attempt < MAX_RETRIES:
                    logger.info(f"[{request_id}] Connection failed. Retrying in {retry_delay}s...")
                    time.sleep(retry_delay)
                    retry_delay = min(retry_delay * 2, MAX_RETRY_DELAY)
                else:
                    logger.error(f"[{request_id}] All retry attempts exhausted due to connection errors")
                    raise OpenAIError("Unable to connect to AI service. Please check your internet connection and try again.")
            
            except OpenAIError as e:
                last_exception = e
                logger.error(f"[{request_id}] Attempt {attempt}/{MAX_RETRIES} OpenAI API error: {e}")
                
                if attempt < MAX_RETRIES:
                    logger.info(f"[{request_id}] Retrying in {retry_delay}s...")
                    time.sleep(retry_delay)
                    retry_delay = min(retry_delay * 2, MAX_RETRY_DELAY)
                else:
                    logger.error(f"[{request_id}] All retry attempts exhausted")
                    raise
            
            except Exception as e:
                # Unexpected error - don't retry
                logger.error(f"[{request_id}] Unexpected error: {e}", exc_info=True)
                raise OpenAIError(f"Unexpected error during LLM processing: {str(e)}")
        
        # If we get here, all retries failed
        if last_exception:
            raise last_exception
        else:
            raise OpenAIError("Failed to process request after multiple attempts")
    
    def _validate_extracted_data(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and clean the extracted data.
        
        Args:
            result: Raw result from LLM
            
        Returns:
            Validated and cleaned result
        """
        # Ensure required keys exist
        if "extracted_data" not in result:
            result["extracted_data"] = {}
        if "clarification_needed" not in result:
            result["clarification_needed"] = False
        if "clarification_question" not in result:
            result["clarification_question"] = None
        if "confidence" not in result:
            result["confidence"] = 0.5
        if "missing_required_fields" not in result:
            result["missing_required_fields"] = []
        
        # Validate confidence is between 0 and 1
        confidence = result.get("confidence", 0.5)
        if not isinstance(confidence, (int, float)) or confidence < 0 or confidence > 1:
            result["confidence"] = 0.5
        
        # Validate date format if present
        extracted_data = result["extracted_data"]
        if "wedding_date" in extracted_data:
            try:
                # Try to parse the date to ensure it's valid
                date_str = extracted_data["wedding_date"]
                if isinstance(date_str, str):
                    # Parse and validate the date
                    parsed_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    # Check if date is in the future (compare timezone-aware datetimes)
                    from datetime import timezone
                    now_utc = datetime.now(timezone.utc)
                    # Make parsed_date timezone-aware if it isn't
                    if parsed_date.tzinfo is None:
                        parsed_date = parsed_date.replace(tzinfo=timezone.utc)
                    if parsed_date < now_utc:
                        result["clarification_needed"] = True
                        result["clarification_question"] = "The wedding date appears to be in the past. Could you provide a future date?"
                        del extracted_data["wedding_date"]
            except (ValueError, AttributeError) as e:
                logger.warning(f"Invalid date format: {e}")
                # Remove invalid date
                del extracted_data["wedding_date"]
        
        # Validate theme if present
        valid_themes = ["gold-white", "floral", "minimalist", "elegant", "traditional"]
        if "theme" in extracted_data:
            theme = extracted_data["theme"]
            if theme not in valid_themes:
                # Default to elegant if invalid theme
                extracted_data["theme"] = "elegant"
        
        # Ensure boolean fields are actually booleans
        boolean_fields = ["enable_rsvp", "enable_countdown", "enable_doa", "enable_wishes", "enable_schedule"]
        for field in boolean_fields:
            if field in extracted_data and not isinstance(extracted_data[field], bool):
                # Try to convert to boolean
                extracted_data[field] = str(extracted_data[field]).lower() in ['true', '1', 'yes']
        
        return result


# Create a singleton instance
llm_service = LLMService()
