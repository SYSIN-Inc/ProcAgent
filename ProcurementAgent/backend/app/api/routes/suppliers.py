from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import Response

from app.schemas.supplier import SupplierCreate, SupplierKpiBase, SupplierRead, SupplierUpdate
from app.services.supplier_service import SupplierService, get_supplier_service

router = APIRouter(prefix="/suppliers", tags=["suppliers"])

ServiceDep = Annotated[SupplierService, Depends(get_supplier_service)]


@router.get("", response_model=list[SupplierRead])
async def list_suppliers(
    service: ServiceDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[SupplierRead]:
    suppliers = await service.list_suppliers(limit=limit, offset=offset)
    return [SupplierRead.model_validate(item) for item in suppliers]


@router.post("", response_model=SupplierRead, status_code=status.HTTP_201_CREATED)
async def create_supplier(payload: SupplierCreate, service: ServiceDep) -> SupplierRead:
    supplier = await service.create_supplier(payload)
    return SupplierRead.model_validate(supplier)


@router.get("/{supplier_id}", response_model=SupplierRead)
async def get_supplier(supplier_id: UUID, service: ServiceDep) -> SupplierRead:
    supplier = await service.get_supplier(supplier_id)
    return SupplierRead.model_validate(supplier)


@router.put("/{supplier_id}", response_model=SupplierRead)
async def update_supplier(
    supplier_id: UUID,
    payload: SupplierUpdate,
    service: ServiceDep,
) -> SupplierRead:
    supplier = await service.update_supplier(supplier_id, payload)
    return SupplierRead.model_validate(supplier)


@router.delete("/{supplier_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_supplier(supplier_id: UUID, service: ServiceDep) -> Response:
    await service.delete_supplier(supplier_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/{supplier_id}/kpis", response_model=SupplierRead)
async def upsert_supplier_kpis(
    supplier_id: UUID,
    payload: list[SupplierKpiBase],
    service: ServiceDep,
) -> SupplierRead:
    supplier = await service.upsert_kpis(supplier_id, payload)
    return SupplierRead.model_validate(supplier)

