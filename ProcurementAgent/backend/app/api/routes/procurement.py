from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.schemas.procurement import (
    ApprovalDecision,
    PurchaseRequestCreate,
    PurchaseRequestRead,
    PurchaseRequestStatusUpdate,
    PurchaseRequestUpdate,
)
from app.services.procurement_service import ProcurementService, get_procurement_service

router = APIRouter(prefix="/procurement", tags=["procurement"])

ServiceDep = Annotated[ProcurementService, Depends(get_procurement_service)]


@router.get("/requests", response_model=list[PurchaseRequestRead])
async def list_purchase_requests(
    service: ServiceDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[PurchaseRequestRead]:
    result = await service.list_requests(limit=limit, offset=offset)
    return [PurchaseRequestRead.model_validate(entity) for entity in result]


@router.post("/requests", response_model=PurchaseRequestRead, status_code=201)
async def create_purchase_request(
    payload: PurchaseRequestCreate,
    service: ServiceDep,
) -> PurchaseRequestRead:
    entity = await service.create_request(payload)
    return PurchaseRequestRead.model_validate(entity)


@router.get("/requests/{request_id}", response_model=PurchaseRequestRead)
async def get_purchase_request(request_id: UUID, service: ServiceDep) -> PurchaseRequestRead:
    entity = await service.get_request(request_id)
    return PurchaseRequestRead.model_validate(entity)


@router.put("/requests/{request_id}", response_model=PurchaseRequestRead)
async def update_purchase_request(request_id: UUID, payload: PurchaseRequestUpdate, service: ServiceDep) -> PurchaseRequestRead:
    entity = await service.update_request(request_id, payload)
    return PurchaseRequestRead.model_validate(entity)


@router.patch("/requests/{request_id}/status", response_model=PurchaseRequestRead)
async def update_purchase_request_status(
    request_id: UUID,
    payload: PurchaseRequestStatusUpdate,
    service: ServiceDep,
) -> PurchaseRequestRead:
    entity = await service.update_status(request_id, payload)
    return PurchaseRequestRead.model_validate(entity)


@router.post("/approvals/{approval_id}/decision", response_model=PurchaseRequestRead)
async def record_approval_decision(
    approval_id: UUID,
    payload: ApprovalDecision,
    service: ServiceDep,
) -> PurchaseRequestRead:
    approval = await service.record_approval_decision(approval_id, payload)
    purchase_request = await service.get_request(approval.purchase_request_id)
    return PurchaseRequestRead.model_validate(purchase_request)

