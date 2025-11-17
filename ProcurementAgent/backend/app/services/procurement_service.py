from __future__ import annotations

from typing import Sequence
from uuid import UUID

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.models.procurement import ApprovalEntity, PurchaseRequestEntity, PurchaseRequestStatus
from app.repositories.procurement import ProcurementRepository
from app.schemas.procurement import (
    ApprovalDecision,
    PurchaseRequestCreate,
    PurchaseRequestRead,
    PurchaseRequestStatusUpdate,
    PurchaseRequestUpdate,
)
from app.schemas.supplier import SupplierRead
from app.services.supplier_service import SupplierService, get_supplier_service


class ProcurementService:
    def __init__(
        self,
        repository: ProcurementRepository,
        supplier_service: SupplierService,
    ) -> None:
        self.repository = repository
        self.supplier_service = supplier_service

    async def list_requests(self, limit: int = 50, offset: int = 0) -> Sequence[PurchaseRequestEntity]:
        return await self.repository.list_purchase_requests(limit=limit, offset=offset)

    async def get_request(self, request_id: UUID) -> PurchaseRequestEntity:
        entity = await self.repository.get_purchase_request(request_id)
        if entity is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Purchase request not found")
        return entity

    async def create_request(self, payload: PurchaseRequestCreate) -> PurchaseRequestEntity:
        supplier_ids = set(payload.vendor_ids)
        if supplier_ids:
            await self._validate_suppliers_exist(supplier_ids)
        return await self.repository.create_purchase_request(payload)

    async def update_request(self, request_id: UUID, payload: PurchaseRequestUpdate) -> PurchaseRequestEntity:
        entity = await self.repository.update_purchase_request(request_id, payload)
        if entity is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Purchase request not found")
        return entity

    async def update_status(self, request_id: UUID, payload: PurchaseRequestStatusUpdate) -> PurchaseRequestEntity:
        entity = await self.repository.update_status(request_id, payload.status, notes=payload.notes)
        if entity is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Purchase request not found")
        return entity

    async def record_approval_decision(self, approval_id: UUID, payload: ApprovalDecision) -> ApprovalEntity:
        approval = await self.repository.record_approval_decision(
            approval_id,
            payload.decision,
            payload.decision_reason,
        )
        if approval is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Approval not found")
        return approval

    async def _validate_suppliers_exist(self, supplier_ids: set[str]) -> None:
        existing_suppliers: list[SupplierRead] = []
        for supplier_id in supplier_ids:
            try:
                supplier_uuid = UUID(supplier_id)
            except ValueError as exc:  # pragma: no cover - defensive
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid supplier ID format: {supplier_id}",
                ) from exc

            supplier = await self.supplier_service.get_supplier(supplier_uuid)
            existing_suppliers.append(supplier)

        if len(existing_suppliers) != len(supplier_ids):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Supplier validation failed")


async def get_procurement_service(
    session: AsyncSession = Depends(get_session),
    supplier_service: SupplierService = Depends(get_supplier_service),
) -> ProcurementService:
    repository = ProcurementRepository(session)
    return ProcurementService(repository=repository, supplier_service=supplier_service)

