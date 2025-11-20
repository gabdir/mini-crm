from typing import Optional, List
from decimal import Decimal
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, get_current_organization
from app.services.deal_service import DealService
from app.schemas.deal import DealCreate, DealUpdate, DealResponse, DealListResponse
from app.models.deal import DealStatus, DealStage
from app.models.user import User

router = APIRouter(prefix="/deals", tags=["deals"])


@router.post("", response_model=DealResponse, status_code=201)
async def create_deal(
    data: DealCreate,
    current_user: User = Depends(get_current_user),
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, _ = org_context
    deal_service = DealService(db)
    return await deal_service.create_deal(organization_id, current_user.id, data)


@router.get("", response_model=DealListResponse)
async def get_deals(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None, description="Comma-separated list of statuses: new,in_progress,won,lost"),
    stage: Optional[str] = Query(None, description="Stage: qualification,proposal,negotiation,closed"),
    min_amount: Optional[Decimal] = Query(None),
    max_amount: Optional[Decimal] = Query(None),
    owner_id: Optional[int] = Query(None),
    order_by: Optional[str] = Query(None),
    order: str = Query("asc", pattern="^(asc|desc)$"),
    current_user: User = Depends(get_current_user),
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, user_role = org_context
    deal_service = DealService(db)
    
    status_list = None
    if status:
        try:
            status_list = [DealStatus(s.strip()) for s in status.split(",")]
        except ValueError:
            status_list = None
    
    stage_enum = None
    if stage:
        try:
            stage_enum = DealStage(stage.strip())
        except ValueError:
            stage_enum = None
    
    return await deal_service.get_deals(
        organization_id=organization_id,
        user_id=current_user.id,
        user_role=user_role,
        page=page,
        page_size=page_size,
        status=status_list,
        stage=stage_enum,
        min_amount=min_amount,
        max_amount=max_amount,
        owner_id=owner_id,
        order_by=order_by,
        order=order,
    )


@router.get("/{deal_id}", response_model=DealResponse)
async def get_deal(
    deal_id: int,
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, _ = org_context
    deal_service = DealService(db)
    return await deal_service.get_deal(deal_id, organization_id)


@router.patch("/{deal_id}", response_model=DealResponse)
async def update_deal(
    deal_id: int,
    data: DealUpdate,
    current_user: User = Depends(get_current_user),
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, user_role = org_context
    deal_service = DealService(db)
    return await deal_service.update_deal(
        deal_id, organization_id, current_user.id, user_role, data
    )

