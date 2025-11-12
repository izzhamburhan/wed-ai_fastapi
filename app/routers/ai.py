"""
AI/LLM Router for Wedding Card Generation

This router handles endpoints related to AI-assisted wedding card creation,
including natural language prompt processing and data extraction.
"""

import logging
from fastapi import APIRouter, HTTPException, status
from typing import Dict, Any
from openai import OpenAIError

from app.schemas.ai import LLMPromptRequest, LLMPromptResponse
from app.services.llm_service import llm_service

# Configure logging
logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/generate", response_model=LLMPromptResponse, status_code=status.HTTP_200_OK)
async def generate_card_from_prompt(request: LLMPromptRequest) -> LLMPromptResponse:
    """
    Process a natural language prompt and extract wedding card data.
    
    This endpoint uses an LLM to parse user prompts and extract structured
    wedding card information. It supports multi-turn conversations and can
    merge new extractions with existing data.
    
    Args:
        request: LLMPromptRequest containing the user's prompt and optional context
        
    Returns:
        LLMPromptResponse with extracted data, clarification needs, and confidence score
        
    Raises:
        HTTPException: 400 if OpenAI API key is not configured
        HTTPException: 503 if the LLM service is unavailable
        HTTPException: 500 for other server errors
    """
    try:
        logger.info(f"Processing LLM prompt: {request.prompt[:100]}...")
        
        # Convert conversation history to the format expected by the service
        conversation_history = None
        if request.conversation_history:
            conversation_history = [
                {"role": msg.role, "content": msg.content}
                for msg in request.conversation_history
            ]
        
        # Extract wedding data from the prompt
        result = llm_service.extract_wedding_data(
            prompt=request.prompt,
            conversation_history=conversation_history,
            existing_data=request.existing_data
        )
        
        # Determine if we have enough data to create a card
        required_fields = ["groom_name", "bride_name", "wedding_date", "wedding_time", "venue", "location"]
        extracted_data = result.get("extracted_data", {})
        missing_fields = [field for field in required_fields if field not in extracted_data]
        
        # Update missing fields in the result
        result["missing_required_fields"] = missing_fields
        
        # Add a helpful message based on the extraction status
        if not missing_fields and result.get("confidence", 0) >= 0.7:
            result["message"] = "Great! I've extracted all the required information. You can now preview and publish your card."
        elif result.get("clarification_needed"):
            result["message"] = "I need a bit more information to complete your card."
        else:
            result["message"] = "I've extracted some information. Please provide more details to complete your card."
        
        logger.info(f"Successfully processed prompt. Confidence: {result.get('confidence', 0)}")
        
        return LLMPromptResponse(**result)
        
    except ValueError as e:
        # OpenAI API key not configured
        logger.error(f"Configuration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "LLM_NOT_CONFIGURED",
                "message": str(e),
                "suggestion": "Please configure OPENAI_API_KEY in environment variables or use Manual Mode instead."
            }
        )
    
    except OpenAIError as e:
        # OpenAI API error (rate limit, service unavailable, etc.)
        logger.error(f"OpenAI API error: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "error": "LLM_SERVICE_UNAVAILABLE",
                "message": "The AI service is temporarily unavailable. Please try again in a moment or use Manual Mode.",
                "technical_details": str(e)
            }
        )
    
    except Exception as e:
        # Unexpected error
        logger.error(f"Unexpected error in AI generation: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred while processing your request. Please try again or use Manual Mode.",
                "technical_details": str(e)
            }
        )


@router.get("/health", status_code=status.HTTP_200_OK)
async def check_ai_health() -> Dict[str, Any]:
    """
    Check the health status of the AI/LLM service.
    
    Returns:
        Dict with service status and configuration information
    """
    try:
        # Check if OpenAI client is configured
        is_configured = llm_service.client is not None
        
        return {
            "status": "healthy" if is_configured else "not_configured",
            "service": "openai",
            "configured": is_configured,
            "message": "AI service is ready" if is_configured else "OpenAI API key not configured"
        }
    except Exception as e:
        logger.error(f"Error checking AI health: {e}")
        return {
            "status": "error",
            "service": "openai",
            "configured": False,
            "message": str(e)
        }
