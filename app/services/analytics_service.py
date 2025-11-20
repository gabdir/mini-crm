from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.repositories.deal_repository import DealRepository
from app.repositories.organization_repository import OrganizationRepository
from app.schemas.analytics import DealSummaryResponse, DealFunnelResponse
from app.models.deal import Deal, DealStatus


class AnalyticsService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.deal_repo = DealRepository(session)

    async def get_deals_summary(self, organization_id: int) -> DealSummaryResponse:
        summary = await self.deal_repo.get_deals_summary(organization_id)

        thirty_days_ago = (datetime.now(timezone.utc) - timedelta(days=30)).replace(tzinfo=None)
        query = select(func.count(Deal.id)).where(
            Deal.organization_id == organization_id,
            Deal.status == DealStatus.NEW,
            Deal.created_at >= thirty_days_ago,
        )
        result = await self.session.execute(query)
        new_deals_last_30_days = result.scalar() or 0

        summary["new_deals_last_30_days"] = new_deals_last_30_days

        return DealSummaryResponse(**summary)

    async def get_deals_funnel(self, organization_id: int) -> DealFunnelResponse:
        funnel = await self.deal_repo.get_funnel(organization_id)
        return DealFunnelResponse(**funnel)

