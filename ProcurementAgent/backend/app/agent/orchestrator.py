from __future__ import annotations

import re
from uuid import UUID

from app.agent.llm import LLMClient
from app.agent.prompts import build_prompt
from app.agent.store import AgentConversationStore
from app.schemas.agent import AgentChatRequest, AgentChatResponse, AgentMessage


class AgentOrchestrator:
    def __init__(self, llm_client: LLMClient, store: AgentConversationStore) -> None:
        self._llm_client = llm_client
        self._store = store

    async def handle_chat(self, chat_request: AgentChatRequest, context: dict) -> AgentChatResponse:
        session_id = await self._store.ensure_session(chat_request.session_id)

        user_message = AgentMessage(role="user", content=chat_request.user_message)
        await self._store.append_message(session_id, user_message)

        prompt = build_prompt(chat_request.user_message, context)
        llm_output = await self._llm_client.generate(prompt, context=context)

        assistant_message = AgentMessage(role="assistant", content=llm_output)
        await self._store.append_message(session_id, assistant_message)

        suggested_actions = self._extract_actions(llm_output)
        summary = self._extract_summary(llm_output)

        messages = await self._store.get_messages(session_id)
        return AgentChatResponse(
            session_id=session_id,
            messages=messages,
            suggested_actions=suggested_actions,
            procurement_summary=summary,
        )

    @staticmethod
    def _extract_actions(response_text: str) -> list[str]:
        bullets = re.findall(r"(?:^|\n)-\s*(.+)", response_text)
        return [bullet.strip() for bullet in bullets][:5]

    @staticmethod
    def _extract_summary(response_text: str) -> str | None:
        paragraphs = [p.strip() for p in response_text.split("\n\n") if p.strip()]
        return paragraphs[0] if paragraphs else None

