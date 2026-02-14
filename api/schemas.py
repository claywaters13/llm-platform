from pydantic import BaseModel, Field
from typing import Optional


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    client_id: str = Field(..., description="Required client identifier for cost tracking")
    conversation_id: Optional[str] = Field(None, description="Optional conversation ID for context")
    model: Optional[str] = Field(None, description="Optional model override")
    strategy: Optional[str] = Field(None, description="Optional routing strategy")
    messages: list[ChatMessage] = Field(..., min_length=1)
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None


class ClientCreate(BaseModel):
    client_id: str
    name: Optional[str] = None
    metadata: Optional[dict] = None
