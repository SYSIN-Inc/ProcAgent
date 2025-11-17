from __future__ import annotations

from typing import List, Optional
from uuid import UUID, uuid4

from sqlalchemy import Column, JSON
from sqlmodel import Field, Relationship, SQLModel

from app.models.base import TimestampMixin


class SupplierEntity(SQLModel, TimestampMixin, table=True):
    __tablename__ = "suppliers"

    id: UUID = Field(default_factory=uuid4, primary_key=True, nullable=False)
    name: str = Field(max_length=128, index=True)
    website: Optional[str] = Field(default=None)
    contact_email: Optional[str] = Field(default=None, max_length=256)
    risk_rating: str = Field(default="LOW", max_length=16)
    spend_ytd: float = Field(default=0.0)
    capabilities: list[str] = Field(
        default_factory=list,
        sa_column=Column(JSON, nullable=False, default=list),
    )
    tags: list[str] = Field(
        default_factory=list,
        sa_column=Column(JSON, nullable=False, default=list),
    )
    metadata: dict[str, str] = Field(
        default_factory=dict,
        sa_column=Column(JSON, nullable=False, default=dict),
    )

    kpis: List["SupplierKpiEntity"] = Relationship(
        back_populates="supplier",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class SupplierKpiEntity(SQLModel, TimestampMixin, table=True):
    __tablename__ = "supplier_kpis"

    id: UUID = Field(default_factory=uuid4, primary_key=True, nullable=False)
    supplier_id: UUID = Field(foreign_key="suppliers.id", nullable=False, index=True)
    name: str = Field(max_length=64)
    value: float
    unit: str = Field(default="")
    trend: Optional[str] = Field(default=None)

    supplier: SupplierEntity = Relationship(back_populates="kpis")

