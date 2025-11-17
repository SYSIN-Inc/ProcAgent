from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field
from pydantic.config import ConfigDict

from app.models.procurement import ApprovalStage, PurchaseRequestStatus


class ApprovalBase(BaseModel):
    stage: ApprovalStage
    approver_email: str


class ApprovalRead(ApprovalBase):
    id: UUID
    decision: Optional[str] = None
    decision_reason: Optional[str] = None
    decided_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ApprovalDecision(BaseModel):
    decision: str = Field(pattern="^(APPROVED|REJECTED)$")
    decision_reason: Optional[str] = None


class PurchaseRequestBase(BaseModel):
    title: str
    description: str
    requester_email: str
    amount: float
    currency: str = Field(default="USD", min_length=3, max_length=3)
    cost_center: Optional[str] = None
    category: Optional[str] = None
    priority: str = Field(default="MEDIUM")
    vendor_ids: list[str] = Field(default_factory=list)
    needed_by: Optional[datetime] = None
    notes: Optional[str] = None


class PurchaseRequestCreate(PurchaseRequestBase):
    approvals: list[ApprovalBase] = Field(default_factory=list)


class PurchaseRequestUpdate(PurchaseRequestBase):
    status: PurchaseRequestStatus = PurchaseRequestStatus.DRAFT


class PurchaseRequestRead(PurchaseRequestBase):
    id: UUID
    status: PurchaseRequestStatus
    approvals: list[ApprovalRead]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PurchaseRequestStatusUpdate(BaseModel):
    status: PurchaseRequestStatus
    notes: Optional[str] = None

