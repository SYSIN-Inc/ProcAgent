from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel
from pydantic.config import ConfigDict


class SupplierBase(BaseModel):
    name: str
    website: Optional[str] = None
    contact_email: Optional[str] = None
    risk_rating: str = "LOW"
    spend_ytd: float = 0.0
    capabilities: list[str] = []
    tags: list[str] = []
    metadata: dict[str, str] = {}


class SupplierCreate(SupplierBase):
    pass


class SupplierUpdate(SupplierBase):
    pass


class SupplierRead(SupplierBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SupplierKpiBase(BaseModel):
    name: str
    value: float
    unit: str = ""
    trend: Optional[str] = None


class SupplierKpiRead(SupplierKpiBase):
    id: UUID
    supplier_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

