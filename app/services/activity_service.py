from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from app.repositories.activity_repository import ActivityRepository
from app.repositories.deal_repository import DealRepository
from app.schemas.activity import ActivityCreate, ActivityResponse, ActivityListResponse
from app.models.activity import ActivityType


class ActivityService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.activity_repo = ActivityRepository(session)
        self.deal_repo = DealRepository(session)

    async def create_activity(
        self, deal_id: int, organization_id: int, author_id: int, data: ActivityCreate
    ) -> ActivityResponse:
        deal = await self.deal_repo.get_by_id(deal_id)
        if not deal or deal.organization_id != organization_id:
            raise HTTPException(status_code=404, detail="Deal not found")

        if data.type != ActivityType.COMMENT.value:
            raise HTTPException(
                status_code=400, detail="Only comment type can be created manually"
            )

        activity = await self.activity_repo.create(
            deal_id=deal_id,
            author_id=author_id,
            type=data.type,
            payload=data.payload,
        )
        await self.session.commit()

        return ActivityResponse.model_validate(activity)

    async def get_activities(
        self,
        deal_id: int,
        organization_id: int,
        page: int = 1,
        page_size: int = 20,
    ) -> ActivityListResponse:
        deal = await self.deal_repo.get_by_id(deal_id)
        if not deal or deal.organization_id != organization_id:
            raise HTTPException(status_code=404, detail="Deal not found")

        skip = (page - 1) * page_size
        activities = await self.activity_repo.get_by_deal(
            deal_id=deal_id, skip=skip, limit=page_size
        )

        total = len(activities)

        return ActivityListResponse(
            items=[ActivityResponse.model_validate(a) for a in activities],
            total=total,
            page=page,
            page_size=page_size,
        )

