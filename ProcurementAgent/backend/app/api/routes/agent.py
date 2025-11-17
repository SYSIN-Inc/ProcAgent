from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.schemas.agent import AgentChatRequest, AgentChatResponse
from app.services.agent_service import AgentService, get_agent_service

router = APIRouter(prefix="/agent", tags=["agent"])

ServiceDep = Annotated[AgentService, Depends(get_agent_service)]


@router.post("/chat", response_model=AgentChatResponse)
async def agent_chat(
    payload: AgentChatRequest,
    service: ServiceDep,
) -> AgentChatResponse:
    return await service.chat(payload)

