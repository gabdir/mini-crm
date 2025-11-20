from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_

from app.models.contact import Contact
from app.repositories.base import BaseRepository


class ContactRepository(BaseRepository[Contact]):
    def __init__(self, session: AsyncSession):
        super().__init__(Contact, session)

    async def search(
        self,
        organization_id: int,
        search: Optional[str] = None,
        owner_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Contact]:
        query = select(Contact).where(Contact.organization_id == organization_id)

        if search:
            query = query.where(
                or_(
                    Contact.name.ilike(f"%{search}%"),
                    Contact.email.ilike(f"%{search}%"),
                )
            )

        if owner_id:
            query = query.where(Contact.owner_id == owner_id)

        query = query.offset(skip).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def has_deals(self, contact_id: int) -> bool:
        from app.models.deal import Deal

        query = select(Deal).where(Deal.contact_id == contact_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none() is not None

