from typing import Dict, Any
from pydantic import BaseModel


class DealSummaryResponse(BaseModel):
    by_status: Dict[str, Dict[str, Any]]
    total_count: int
    total_amount: float
    won_avg_amount: float
    new_deals_last_30_days: int


class DealFunnelResponse(BaseModel):
    by_stage: Dict[str, Dict[str, int]]
    stage_totals: Dict[str, int]
    conversion: Dict[str, float]

