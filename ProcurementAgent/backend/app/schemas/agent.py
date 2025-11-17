from datetime import datetime
from typing import Any, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class AgentToolInvocation(BaseModel):
    tool_name: str
    input_payload: dict[str, Any]
    output_payload: dict[str, Any] | None = None
    latency_ms: int | None = None


class AgentMessage(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    role: str
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    tool_invocations: list[AgentToolInvocation] = Field(default_factory=list)


class AgentChatRequest(BaseModel):
    session_id: UUID | None = None
    user_message: str
    context: dict[str, Any] = Field(default_factory=dict)


class AgentChatResponse(BaseModel):
    session_id: UUID
    messages: list[AgentMessage]
    suggested_actions: list[str] = Field(default_factory=list)
    procurement_summary: Optional[str] = None

