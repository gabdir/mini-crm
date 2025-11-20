from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, get_current_organization
from app.services.contact_service import ContactService
from app.schemas.contact import ContactCreate, ContactUpdate, ContactResponse, ContactListResponse
from app.models.user import User

router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.post("", response_model=ContactResponse, status_code=201)
async def create_contact(
    data: ContactCreate,
    current_user: User = Depends(get_current_user),
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, user_role = org_context
    contact_service = ContactService(db)
    return await contact_service.create_contact(organization_id, current_user.id, data)


@router.get("", response_model=ContactListResponse)
async def get_contacts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    owner_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, user_role = org_context
    contact_service = ContactService(db)
    return await contact_service.get_contacts(
        organization_id=organization_id,
        user_id=current_user.id,
        user_role=user_role,
        page=page,
        page_size=page_size,
        search=search,
        owner_id=owner_id,
    )


@router.get("/{contact_id}", response_model=ContactResponse)
async def get_contact(
    contact_id: int,
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, _ = org_context
    contact_service = ContactService(db)
    return await contact_service.get_contact(contact_id, organization_id)


@router.patch("/{contact_id}", response_model=ContactResponse)
async def update_contact(
    contact_id: int,
    data: ContactUpdate,
    current_user: User = Depends(get_current_user),
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, user_role = org_context
    contact_service = ContactService(db)
    return await contact_service.update_contact(
        contact_id, organization_id, current_user.id, user_role, data
    )


@router.delete("/{contact_id}", status_code=204)
async def delete_contact(
    contact_id: int,
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, _ = org_context
    contact_service = ContactService(db)
    await contact_service.delete_contact(contact_id, organization_id)

