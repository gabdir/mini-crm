from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, get_current_organization
from app.services.activity_service import ActivityService
from app.schemas.activity import ActivityCreate, ActivityResponse, ActivityListResponse
from app.models.user import User

router = APIRouter(prefix="/deals/{deal_id}/activities", tags=["activities"])


@router.post("", response_model=ActivityResponse, status_code=201)
async def create_activity(
    deal_id: int,
    data: ActivityCreate,
    current_user: User = Depends(get_current_user),
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, _ = org_context
    activity_service = ActivityService(db)
    return await activity_service.create_activity(
        deal_id, organization_id, current_user.id, data
    )


@router.get("", response_model=ActivityListResponse)
async def get_activities(
    deal_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, _ = org_context
    activity_service = ActivityService(db)
    return await activity_service.get_activities(
        deal_id, organization_id, page, page_size
    )

