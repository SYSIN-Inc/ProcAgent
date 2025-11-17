from __future__ import annotations

from typing import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.supplier import SupplierEntity, SupplierKpiEntity
from app.schemas.supplier import SupplierCreate, SupplierUpdate


class SupplierRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_suppliers(self, limit: int = 50, offset: int = 0) -> Sequence[SupplierEntity]:
        result = await self.session.exec(
            select(SupplierEntity)
            .options(selectinload(SupplierEntity.kpis))
            .order_by(SupplierEntity.name.asc())
            .offset(offset)
            .limit(limit)
        )
        return result.all()

    async def get_supplier(self, supplier_id: UUID) -> SupplierEntity | None:
        result = await self.session.exec(
            select(SupplierEntity)
            .where(SupplierEntity.id == supplier_id)
            .options(selectinload(SupplierEntity.kpis))
        )
        return result.one_or_none()

    async def create_supplier(self, payload: SupplierCreate) -> SupplierEntity:
        entity = SupplierEntity(**payload.model_dump())
        self.session.add(entity)
        await self.session.commit()
        await self.session.refresh(entity)
        return entity

    async def update_supplier(self, supplier_id: UUID, payload: SupplierUpdate) -> SupplierEntity | None:
        entity = await self.get_supplier(supplier_id)
        if entity is None:
            return None

        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(entity, key, value)

        entity.touch()
        self.session.add(entity)
        await self.session.commit()
        await self.session.refresh(entity)
        return entity

    async def delete_supplier(self, supplier_id: UUID) -> None:
        entity = await self.get_supplier(supplier_id)
        if entity is None:
            return

        await self.session.delete(entity)
        await self.session.commit()

    async def upsert_kpis(self, supplier_id: UUID, kpis: list[dict]) -> SupplierEntity | None:
        entity = await self.get_supplier(supplier_id)
        if entity is None:
            return None

        entity.kpis.clear()
        for kpi in kpis:
            entity.kpis.append(SupplierKpiEntity(**kpi))

        entity.touch()
        self.session.add(entity)
        await self.session.commit()
        await self.session.refresh(entity)
        return entity

