from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import Depends

from app.agent.llm import build_llm_client
from app.agent.orchestrator import AgentOrchestrator
from app.agent.store import AgentConversationStore
from app.services.procurement_service import ProcurementService, get_procurement_service
from app.services.supplier_service import SupplierService, get_supplier_service
from app.schemas.agent import AgentChatRequest, AgentChatResponse
from app.schemas.procurement import PurchaseRequestRead
from app.schemas.supplier import SupplierRead

_conversation_store = AgentConversationStore()


class AgentService:
    def __init__(
        self,
        orchestrator: AgentOrchestrator,
        procurement_service: ProcurementService,
        supplier_service: SupplierService,
    ) -> None:
        self._orchestrator = orchestrator
        self._procurement_service = procurement_service
        self._supplier_service = supplier_service

    async def chat(self, request: AgentChatRequest) -> AgentChatResponse:
        context = await self._build_context(request.session_id)
        context["user_context"] = request.context
        return await self._orchestrator.handle_chat(request, context=context)

    async def _build_context(self, session_id: UUID | None) -> dict[str, Any]:
        purchase_requests = await self._procurement_service.list_requests(limit=5)
        suppliers = await self._supplier_service.list_suppliers(limit=5)

        request_payloads = [self._serialize_purchase_request(pr) for pr in purchase_requests]
        supplier_payloads = [self._serialize_supplier(supplier) for supplier in suppliers]

        policy_snippets = [
            "All spend above $50,000 requires VP Finance approval.",
            "Preferred suppliers must be used when available for the requested category.",
            "Ensure supplier risk rating is below 'HIGH' for critical systems.",
        ]

        return {
            "session_id": str(session_id) if session_id else None,
            "purchase_requests": request_payloads,
            "suppliers": supplier_payloads,
            "policy_snippets": policy_snippets,
        }

    @staticmethod
    def _serialize_purchase_request(entity: PurchaseRequestRead | Any) -> dict[str, Any]:
        if isinstance(entity, PurchaseRequestRead):
            payload = entity.model_dump()
        else:
            payload = PurchaseRequestRead.model_validate(entity).model_dump()
        return payload

    @staticmethod
    def _serialize_supplier(entity: SupplierRead | Any) -> dict[str, Any]:
        if isinstance(entity, SupplierRead):
            payload = entity.model_dump()
        else:
            payload = SupplierRead.model_validate(entity).model_dump()
        return payload


async def get_agent_service(
    procurement_service: ProcurementService = Depends(get_procurement_service),
    supplier_service: SupplierService = Depends(get_supplier_service),
) -> AgentService:
    orchestrator = AgentOrchestrator(llm_client=build_llm_client(), store=_conversation_store)
    return AgentService(
        orchestrator=orchestrator,
        procurement_service=procurement_service,
        supplier_service=supplier_service,
    )

