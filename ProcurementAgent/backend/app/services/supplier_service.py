from __future__ import annotations

from typing import Sequence
from uuid import UUID

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.models.supplier import SupplierEntity
from app.repositories.supplier import SupplierRepository
from app.schemas.supplier import SupplierCreate, SupplierKpiBase, SupplierRead, SupplierUpdate


class SupplierService:
    def __init__(self, repository: SupplierRepository) -> None:
        self.repository = repository

    async def list_suppliers(self, limit: int = 50, offset: int = 0) -> Sequence[SupplierEntity]:
        return await self.repository.list_suppliers(limit=limit, offset=offset)

    async def get_supplier(self, supplier_id: UUID) -> SupplierEntity:
        supplier = await self.repository.get_supplier(supplier_id)
        if supplier is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
        return supplier

    async def create_supplier(self, payload: SupplierCreate) -> SupplierEntity:
        return await self.repository.create_supplier(payload)

    async def update_supplier(self, supplier_id: UUID, payload: SupplierUpdate) -> SupplierEntity:
        supplier = await self.repository.update_supplier(supplier_id, payload)
        if supplier is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
        return supplier

    async def delete_supplier(self, supplier_id: UUID) -> None:
        await self.repository.delete_supplier(supplier_id)

    async def upsert_kpis(self, supplier_id: UUID, payload: list[SupplierKpiBase]) -> SupplierEntity:
        supplier = await self.repository.upsert_kpis(
            supplier_id,
            [kpi.model_dump() for kpi in payload],
        )
        if supplier is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
        return supplier


async def get_supplier_service(
    session: AsyncSession = Depends(get_session),
) -> SupplierService:
    repository = SupplierRepository(session)
    return SupplierService(repository=repository)

