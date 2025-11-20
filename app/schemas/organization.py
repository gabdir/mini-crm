from datetime import datetime
from typing import List
from pydantic import BaseModel


class OrganizationResponse(BaseModel):
    id: int
    name: str
    created_at: datetime

    model_config = {"from_attributes": True}


class OrganizationListResponse(BaseModel):
    organizations: List[OrganizationResponse]

