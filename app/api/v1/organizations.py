from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.services.organization_service import OrganizationService
from app.schemas.organization import OrganizationListResponse
from app.models.user import User

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.get("/me", response_model=OrganizationListResponse)
async def get_my_organizations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    org_service = OrganizationService(db)
    organizations = await org_service.get_user_organizations(current_user.id)
    return OrganizationListResponse(organizations=organizations)

