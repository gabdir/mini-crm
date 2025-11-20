from typing import List, Optional
from decimal import Decimal
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from app.repositories.deal_repository import DealRepository
from app.repositories.contact_repository import ContactRepository
from app.repositories.activity_repository import ActivityRepository
from app.schemas.deal import DealCreate, DealUpdate, DealResponse, DealListResponse
from app.models.deal import Deal, DealStatus, DealStage
from app.models.organization import OrganizationRole

STAGE_ORDER = {
    DealStage.QUALIFICATION: 0,
    DealStage.PROPOSAL: 1,
    DealStage.NEGOTIATION: 2,
    DealStage.CLOSED: 3,
}


class DealService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.deal_repo = DealRepository(session)
        self.contact_repo = ContactRepository(session)
        self.activity_repo = ActivityRepository(session)

    async def create_deal(
        self, organization_id: int, owner_id: int, data: DealCreate
    ) -> DealResponse:
        contact = await self.contact_repo.get_by_id(data.contact_id)
        if not contact or contact.organization_id != organization_id:
            raise HTTPException(status_code=404, detail="Contact not found")

        deal = await self.deal_repo.create(
            organization_id=organization_id,
            contact_id=data.contact_id,
            owner_id=owner_id,
            title=data.title,
            amount=data.amount,
            currency=data.currency,
            status=DealStatus.NEW,
            stage=DealStage.QUALIFICATION,
        )
        await self.session.commit()

        await self.activity_repo.create(
            deal_id=deal.id,
            author_id=None,
            type="system",
            payload={"action": "deal_created", "title": deal.title},
        )
        await self.session.commit()

        return DealResponse.model_validate(deal)

    async def get_deals(
        self,
        organization_id: int,
        user_id: int,
        user_role: str,
        page: int = 1,
        page_size: int = 20,
        status: Optional[List[DealStatus]] = None,
        stage: Optional[DealStage] = None,
        min_amount: Optional[Decimal] = None,
        max_amount: Optional[Decimal] = None,
        owner_id: Optional[int] = None,
        order_by: Optional[str] = None,
        order: str = "asc",
    ) -> DealListResponse:
        if owner_id and user_role == OrganizationRole.MEMBER.value:
            owner_id = user_id

        skip = (page - 1) * page_size
        deals = await self.deal_repo.search(
            organization_id=organization_id,
            status=status,
            stage=stage,
            min_amount=min_amount,
            max_amount=max_amount,
            owner_id=owner_id,
            order_by=order_by,
            order=order,
            skip=skip,
            limit=page_size,
        )

        total = len(deals)

        return DealListResponse(
            items=[DealResponse.model_validate(d) for d in deals],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_deal(self, deal_id: int, organization_id: int) -> DealResponse:
        deal = await self.deal_repo.get_by_id(deal_id)
        if not deal or deal.organization_id != organization_id:
            raise HTTPException(status_code=404, detail="Deal not found")
        return DealResponse.model_validate(deal)

    async def update_deal(
        self,
        deal_id: int,
        organization_id: int,
        user_id: int,
        user_role: str,
        data: DealUpdate,
    ) -> DealResponse:
        deal = await self.deal_repo.get_by_id(deal_id)
        if not deal or deal.organization_id != organization_id:
            raise HTTPException(status_code=404, detail="Deal not found")

        if user_role == OrganizationRole.MEMBER.value and deal.owner_id != user_id:
            raise HTTPException(status_code=403, detail="Not enough permissions")

        update_data = {}
        old_status = deal.status
        old_stage = deal.stage

        if data.title is not None:
            update_data["title"] = data.title
        if data.amount is not None:
            update_data["amount"] = data.amount
        if data.currency is not None:
            update_data["currency"] = data.currency

        if data.status is not None:
            if data.status == DealStatus.WON:
                amount = data.amount if data.amount is not None else deal.amount
                if amount <= 0:
                    raise HTTPException(
                        status_code=400, detail="Cannot set won status with amount <= 0"
                    )
            update_data["status"] = data.status

        if data.stage is not None:
            if data.stage != old_stage:
                new_stage_order = STAGE_ORDER.get(data.stage, 999)
                old_stage_order = STAGE_ORDER.get(old_stage, 999)

                if (
                    new_stage_order < old_stage_order
                    and user_role == OrganizationRole.MEMBER.value
                ):
                    raise HTTPException(
                        status_code=400, detail="Stage rollback not allowed"
                    )

                update_data["stage"] = data.stage

        if update_data:
            update_data["updated_at"] = datetime.now(timezone.utc).replace(tzinfo=None)
            await self.deal_repo.update(deal_id, **update_data)
            await self.session.commit()

            if data.status and data.status != old_status:
                await self.activity_repo.create(
                    deal_id=deal_id,
                    author_id=user_id,
                    type="status_changed",
                    payload={
                        "old_status": old_status.value,
                        "new_status": data.status.value,
                    },
                )

            if data.stage and data.stage != old_stage:
                await self.activity_repo.create(
                    deal_id=deal_id,
                    author_id=user_id,
                    type="stage_changed",
                    payload={
                        "old_stage": old_stage.value,
                        "new_stage": data.stage.value,
                    },
                )

            await self.session.commit()

        deal = await self.deal_repo.get_by_id(deal_id)
        return DealResponse.model_validate(deal)

