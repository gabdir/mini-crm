from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.organization import Organization, OrganizationMember, OrganizationRole
from app.models.user import User
from app.repositories.base import BaseRepository


class OrganizationRepository(BaseRepository[Organization]):
    def __init__(self, session: AsyncSession):
        super().__init__(Organization, session)

    async def get_user_organizations(self, user_id: int) -> List[Organization]:
        query = (
            select(Organization)
            .join(OrganizationMember)
            .where(OrganizationMember.user_id == user_id)
            .options(selectinload(Organization.members))
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_user_membership(
        self, organization_id: int, user_id: int
    ) -> Optional[OrganizationMember]:
        query = select(OrganizationMember).where(
            OrganizationMember.organization_id == organization_id,
            OrganizationMember.user_id == user_id,
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def add_member(
        self, organization_id: int, user_id: int, role: OrganizationRole
    ) -> OrganizationMember:
        member = OrganizationMember(
            organization_id=organization_id, user_id=user_id, role=role
        )
        self.session.add(member)
        await self.session.flush()
        await self.session.refresh(member)
        return member

