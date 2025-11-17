import asyncio
from collections import defaultdict
from typing import DefaultDict
from uuid import UUID, uuid4

from app.schemas.agent import AgentMessage


class AgentConversationStore:
    def __init__(self) -> None:
        self._sessions: DefaultDict[UUID, list[AgentMessage]] = defaultdict(list)
        self._lock = asyncio.Lock()

    async def create_session(self) -> UUID:
        session_id = uuid4()
        async with self._lock:
            self._sessions[session_id] = []
        return session_id

    async def append_message(self, session_id: UUID, message: AgentMessage) -> None:
        async with self._lock:
            self._sessions[session_id].append(message)

    async def get_messages(self, session_id: UUID) -> list[AgentMessage]:
        async with self._lock:
            return list(self._sessions.get(session_id, []))

    async def ensure_session(self, session_id: UUID | None) -> UUID:
        if session_id is None:
            return await self.create_session()
        async with self._lock:
            self._sessions.setdefault(session_id, [])
        return session_id

