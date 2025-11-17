from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import List, Optional
from uuid import UUID, uuid4

from sqlalchemy import Column, Enum as SqlEnum, JSON
from sqlmodel import Field, Relationship, SQLModel

from app.models.base import TimestampMixin


class PurchaseRequestStatus(str, Enum):
    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    ORDERED = "ORDERED"
    CLOSED = "CLOSED"


class ApprovalStage(str, Enum):
    ANALYST = "ANALYST"
    MANAGER = "MANAGER"
    FINANCE = "FINANCE"
    LEGAL = "LEGAL"
    CFO = "CFO"


class PurchaseRequestEntity(SQLModel, TimestampMixin, table=True):
    __tablename__ = "purchase_requests"

    id: UUID = Field(default_factory=uuid4, primary_key=True, nullable=False)
    title: str
    description: str
    requester_email: str = Field(index=True)
    amount: float
    currency: str = Field(default="USD", max_length=3)
    cost_center: Optional[str] = Field(default=None, max_length=32)
    category: Optional[str] = Field(default=None, max_length=64)
    priority: str = Field(default="MEDIUM", max_length=16)
    status: PurchaseRequestStatus = Field(
        default=PurchaseRequestStatus.DRAFT,
        sa_column=Column(SqlEnum(PurchaseRequestStatus), nullable=False),
    )
    vendor_ids: list[str] = Field(
        default_factory=list,
        sa_column=Column(JSON, nullable=False, default=list),
    )
    needed_by: Optional[datetime] = Field(default=None)
    notes: Optional[str] = Field(default=None)

    approvals: List["ApprovalEntity"] = Relationship(
        back_populates="purchase_request",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class ApprovalEntity(SQLModel, TimestampMixin, table=True):
    __tablename__ = "approvals"

    id: UUID = Field(default_factory=uuid4, primary_key=True, nullable=False)
    purchase_request_id: UUID = Field(foreign_key="purchase_requests.id", nullable=False, index=True)
    stage: ApprovalStage = Field(
        sa_column=Column(SqlEnum(ApprovalStage), nullable=False),
    )
    approver_email: str = Field(nullable=False, max_length=256)
    decision: Optional[str] = Field(default=None, max_length=16)
    decision_reason: Optional[str] = Field(default=None)
    decided_at: Optional[datetime] = Field(default=None)

    purchase_request: PurchaseRequestEntity = Relationship(back_populates="approvals")

