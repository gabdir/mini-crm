from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel


class TaskCreate(BaseModel):
    deal_id: int
    title: str
    description: Optional[str] = None
    due_date: date


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[date] = None
    is_done: Optional[bool] = None


class TaskResponse(BaseModel):
    id: int
    deal_id: int
    title: str
    description: Optional[str] = None
    due_date: date
    is_done: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TaskListResponse(BaseModel):
    items: List[TaskResponse]
    total: int
    page: int
    page_size: int

