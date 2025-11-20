from typing import List, Optional
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func

from app.models.deal import Deal, DealStatus, DealStage
from app.repositories.base import BaseRepository


class DealRepository(BaseRepository[Deal]):
    def __init__(self, session: AsyncSession):
        super().__init__(Deal, session)

    async def search(
        self,
        organization_id: int,
        status: Optional[List[DealStatus]] = None,
        stage: Optional[DealStage] = None,
        min_amount: Optional[Decimal] = None,
        max_amount: Optional[Decimal] = None,
        owner_id: Optional[int] = None,
        order_by: Optional[str] = None,
        order: str = "asc",
        skip: int = 0,
        limit: int = 100,
    ) -> List[Deal]:
        query = select(Deal).where(Deal.organization_id == organization_id)

        if status:
            query = query.where(Deal.status.in_(status))

        if stage:
            query = query.where(Deal.stage == stage)

        if min_amount:
            query = query.where(Deal.amount >= min_amount)

        if max_amount:
            query = query.where(Deal.amount <= max_amount)

        if owner_id:
            query = query.where(Deal.owner_id == owner_id)

        if order_by and hasattr(Deal, order_by):
            order_attr = getattr(Deal, order_by)
            if order.lower() == "desc":
                query = query.order_by(order_attr.desc())
            else:
                query = query.order_by(order_attr.asc())
        else:
            query = query.order_by(Deal.created_at.desc())

        query = query.offset(skip).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_deals_summary(self, organization_id: int) -> dict:
        query = (
            select(
                Deal.status,
                func.count(Deal.id).label("count"),
                func.sum(Deal.amount).label("total_amount"),
            )
            .where(Deal.organization_id == organization_id)
            .group_by(Deal.status)
        )
        result = await self.session.execute(query)
        rows = result.all()

        summary = {
            "by_status": {},
            "total_count": 0,
            "total_amount": Decimal("0"),
            "won_avg_amount": Decimal("0"),
        }

        won_count = 0
        won_total = Decimal("0")

        for row in rows:
            status = row.status.value
            count = row.count
            total = row.total_amount or Decimal("0")

            summary["by_status"][status] = {
                "count": count,
                "total_amount": float(total),
            }
            summary["total_count"] += count
            summary["total_amount"] += total

            if status == DealStatus.WON.value:
                won_count = count
                won_total = total

        if won_count > 0:
            summary["won_avg_amount"] = float(won_total / won_count)

        return summary

    async def get_funnel(self, organization_id: int) -> dict:
        query = (
            select(
                Deal.stage,
                Deal.status,
                func.count(Deal.id).label("count"),
            )
            .where(Deal.organization_id == organization_id)
            .group_by(Deal.stage, Deal.status)
        )
        result = await self.session.execute(query)
        rows = result.all()

        funnel = {}
        stage_totals = {}

        for row in rows:
            stage = row.stage.value
            status = row.status.value
            count = row.count

            if stage not in funnel:
                funnel[stage] = {}
            funnel[stage][status] = count

            stage_totals[stage] = stage_totals.get(stage, 0) + count

        stages_order = [
            DealStage.QUALIFICATION.value,
            DealStage.PROPOSAL.value,
            DealStage.NEGOTIATION.value,
            DealStage.CLOSED.value,
        ]

        conversion = {}
        prev_total = None
        for stage in stages_order:
            current_total = stage_totals.get(stage, 0)
            if prev_total is not None and prev_total > 0:
                conversion[stage] = round((current_total / prev_total) * 100, 2)
            else:
                conversion[stage] = 100.0
            prev_total = current_total

        return {
            "by_stage": funnel,
            "stage_totals": stage_totals,
            "conversion": conversion,
        }

