from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.organization_repository import OrganizationRepository
from app.models.organization import Organization
from app.schemas.organization import OrganizationResponse


class OrganizationService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.org_repo = OrganizationRepository(session)

    async def get_user_organizations(self, user_id: int) -> List[OrganizationResponse]:
        organizations = await self.org_repo.get_user_organizations(user_id)
        return [OrganizationResponse.model_validate(org) for org in organizations]

    async def get_user_role(self, organization_id: int, user_id: int) -> Optional[str]:
        membership = await self.org_repo.get_user_membership(organization_id, user_id)
        if not membership:
            return None
        return membership.role.value

