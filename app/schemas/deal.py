from datetime import datetime
from typing import Optional, List
from decimal import Decimal
from pydantic import BaseModel

from app.models.deal import DealStatus, DealStage


class DealCreate(BaseModel):
    contact_id: int
    title: str
    amount: Decimal
    currency: str = "USD"


class DealUpdate(BaseModel):
    title: Optional[str] = None
    amount: Optional[Decimal] = None
    currency: Optional[str] = None
    status: Optional[DealStatus] = None
    stage: Optional[DealStage] = None


class DealResponse(BaseModel):
    id: int
    organization_id: int
    contact_id: int
    owner_id: int
    title: str
    amount: Decimal
    currency: str
    status: DealStatus
    stage: DealStage
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DealListResponse(BaseModel):
    items: List[DealResponse]
    total: int
    page: int
    page_size: int

