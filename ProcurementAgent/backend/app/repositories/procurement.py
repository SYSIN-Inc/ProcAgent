from __future__ import annotations

from typing import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.sql import func
from sqlalchemy.sql.expression import Select
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.procurement import ApprovalEntity, PurchaseRequestEntity, PurchaseRequestStatus
from app.schemas.procurement import ApprovalBase, PurchaseRequestCreate, PurchaseRequestUpdate


class ProcurementRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_purchase_requests(self, limit: int = 50, offset: int = 0) -> Sequence[PurchaseRequestEntity]:
        query: Select[tuple[PurchaseRequestEntity]] = (
            select(PurchaseRequestEntity)
            .options(selectinload(PurchaseRequestEntity.approvals))
            .order_by(PurchaseRequestEntity.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.exec(query)
        return result.all()

    async def get_purchase_request(self, request_id: UUID) -> PurchaseRequestEntity | None:
        query = (
            select(PurchaseRequestEntity)
            .where(PurchaseRequestEntity.id == request_id)
            .options(selectinload(PurchaseRequestEntity.approvals))
        )
        result = await self.session.exec(query)
        return result.one_or_none()

    async def create_purchase_request(self, payload: PurchaseRequestCreate) -> PurchaseRequestEntity:
        entity = PurchaseRequestEntity(**payload.model_dump(exclude={"approvals"}))

        for approval in payload.approvals:
            entity.approvals.append(self._build_approval_entity(approval))

        self.session.add(entity)
        await self.session.commit()
        await self.session.refresh(entity)
        return entity

    async def update_purchase_request(
        self,
        request_id: UUID,
        payload: PurchaseRequestUpdate,
    ) -> PurchaseRequestEntity | None:
        entity = await self.get_purchase_request(request_id)
        if entity is None:
            return None

        for key, value in payload.model_dump(exclude_unset=True, exclude={"approvals"}).items():
            setattr(entity, key, value)

        entity.touch()
        self.session.add(entity)
        await self.session.commit()
        await self.session.refresh(entity)
        return entity

    async def update_status(
        self,
        request_id: UUID,
        new_status: PurchaseRequestStatus,
        notes: str | None = None,
    ) -> PurchaseRequestEntity | None:
        entity = await self.get_purchase_request(request_id)
        if entity is None:
            return None

        entity.status = new_status
        if notes:
            entity.notes = notes
        entity.touch()
        self.session.add(entity)
        await self.session.commit()
        await self.session.refresh(entity)
        return entity

    async def record_approval_decision(
        self,
        approval_id: UUID,
        decision: str,
        decision_reason: str | None = None,
    ) -> ApprovalEntity | None:
        query = select(ApprovalEntity).where(ApprovalEntity.id == approval_id)
        result = await self.session.exec(query)
        approval = result.one_or_none()
        if approval is None:
            return None

        approval.decision = decision
        approval.decision_reason = decision_reason
        approval.decided_at = func.now()

        self.session.add(approval)
        await self.session.commit()
        await self.session.refresh(approval)
        return approval

    @staticmethod
    def _build_approval_entity(payload: ApprovalBase) -> ApprovalEntity:
        return ApprovalEntity(**payload.model_dump())

