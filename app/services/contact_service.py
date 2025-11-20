from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from app.repositories.contact_repository import ContactRepository
from app.repositories.deal_repository import DealRepository
from app.schemas.contact import ContactCreate, ContactUpdate, ContactResponse, ContactListResponse
from app.models.contact import Contact
from app.models.organization import OrganizationRole


class ContactService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.contact_repo = ContactRepository(session)
        self.deal_repo = DealRepository(session)

    async def create_contact(
        self, organization_id: int, owner_id: int, data: ContactCreate
    ) -> ContactResponse:
        contact = await self.contact_repo.create(
            organization_id=organization_id,
            owner_id=owner_id,
            **data.model_dump(exclude_none=True),
        )
        await self.session.commit()
        return ContactResponse.model_validate(contact)

    async def get_contacts(
        self,
        organization_id: int,
        user_id: int,
        user_role: str,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        owner_id: Optional[int] = None,
    ) -> ContactListResponse:
        if owner_id and user_role not in [
            OrganizationRole.OWNER.value,
            OrganizationRole.ADMIN.value,
            OrganizationRole.MANAGER.value,
        ]:
            owner_id = user_id

        skip = (page - 1) * page_size
        contacts = await self.contact_repo.search(
            organization_id=organization_id,
            search=search,
            owner_id=owner_id,
            skip=skip,
            limit=page_size,
        )

        total = len(contacts)

        return ContactListResponse(
            items=[ContactResponse.model_validate(c) for c in contacts],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_contact(self, contact_id: int, organization_id: int) -> ContactResponse:
        contact = await self.contact_repo.get_by_id(contact_id)
        if not contact or contact.organization_id != organization_id:
            raise HTTPException(status_code=404, detail="Contact not found")
        return ContactResponse.model_validate(contact)

    async def update_contact(
        self, contact_id: int, organization_id: int, user_id: int, user_role: str, data: ContactUpdate
    ) -> ContactResponse:
        contact = await self.contact_repo.get_by_id(contact_id)
        if not contact or contact.organization_id != organization_id:
            raise HTTPException(status_code=404, detail="Contact not found")

        if user_role == OrganizationRole.MEMBER.value and contact.owner_id != user_id:
            raise HTTPException(status_code=403, detail="Not enough permissions")

        update_data = data.model_dump(exclude_none=True)
        if update_data:
            await self.contact_repo.update(contact_id, **update_data)
            await self.session.commit()
            contact = await self.contact_repo.get_by_id(contact_id)

        return ContactResponse.model_validate(contact)

    async def delete_contact(self, contact_id: int, organization_id: int) -> None:
        contact = await self.contact_repo.get_by_id(contact_id)
        if not contact or contact.organization_id != organization_id:
            raise HTTPException(status_code=404, detail="Contact not found")

        has_deals = await self.contact_repo.has_deals(contact_id)
        if has_deals:
            raise HTTPException(
                status_code=409, detail="Cannot delete contact with active deals"
            )

        await self.contact_repo.delete(contact_id)
        await self.session.commit()

