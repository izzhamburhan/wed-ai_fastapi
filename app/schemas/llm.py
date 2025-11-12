from pydantic import BaseModel, Field
from typing import Optional


class LLMPromptRequest(BaseModel):
    prompt: str = Field(..., min_length=10, max_length=2000)
    conversation_history: Optional[list[dict]] = None
    card_id: Optional[str] = None


class LLMPromptResponse(BaseModel):
    extracted_data: dict
    clarification_needed: bool
    clarification_question: Optional[str] = None
    confidence: float = Field(..., ge=0.0, le=1.0)
