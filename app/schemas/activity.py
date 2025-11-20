from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel


class ActivityCreate(BaseModel):
    type: str
    payload: Dict[str, Any]


class ActivityResponse(BaseModel):
    id: int
    deal_id: int
    author_id: Optional[int] = None
    type: str
    payload: Dict[str, Any]
    created_at: datetime

    model_config = {"from_attributes": True}


class ActivityListResponse(BaseModel):
    items: List[ActivityResponse]
    total: int
    page: int
    page_size: int

