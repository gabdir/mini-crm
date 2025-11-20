from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_organization
from app.services.analytics_service import AnalyticsService
from app.schemas.analytics import DealSummaryResponse, DealFunnelResponse

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/deals/summary", response_model=DealSummaryResponse)
async def get_deals_summary(
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, _ = org_context
    analytics_service = AnalyticsService(db)
    return await analytics_service.get_deals_summary(organization_id)


@router.get("/deals/funnel", response_model=DealFunnelResponse)
async def get_deals_funnel(
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, _ = org_context
    analytics_service = AnalyticsService(db)
    return await analytics_service.get_deals_funnel(organization_id)

