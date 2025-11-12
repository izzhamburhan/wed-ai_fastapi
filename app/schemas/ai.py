"""
Pydantic schemas for AI/LLM endpoints
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class ChatMessage(BaseModel):
    """Represents a single message in the conversation history."""
    role: str = Field(..., description="Role of the message sender (user, assistant, system)")
    content: str = Field(..., description="Content of the message")


class LLMPromptRequest(BaseModel):
    """Request schema for LLM prompt processing."""
    prompt: str = Field(..., min_length=10, max_length=2000, description="User's natural language prompt")
    conversation_history: Optional[List[ChatMessage]] = Field(
        None, 
        description="Previous messages in the conversation"
    )
    card_id: Optional[str] = Field(
        None, 
        description="ID of existing card being edited"
    )
    existing_data: Optional[Dict[str, Any]] = Field(
        None,
        description="Previously extracted card data to merge with new extractions"
    )


class LLMPromptResponse(BaseModel):
    """Response schema for LLM prompt processing."""
    extracted_data: Dict[str, Any] = Field(
        ..., 
        description="Structured wedding card data extracted from the prompt"
    )
    clarification_needed: bool = Field(
        ..., 
        description="Whether the LLM needs clarification from the user"
    )
    clarification_question: Optional[str] = Field(
        None, 
        description="Question to ask the user for clarification"
    )
    confidence: float = Field(
        ..., 
        ge=0.0, 
        le=1.0, 
        description="Confidence score of the extraction (0.0 to 1.0)"
    )
    missing_required_fields: List[str] = Field(
        default_factory=list,
        description="List of required fields that are still missing"
    )
    message: Optional[str] = Field(
        None,
        description="Additional message or context for the user"
    )
