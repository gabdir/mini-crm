import pytest
from datetime import date, timedelta
from decimal import Decimal

from app.services.deal_service import DealService
from app.services.contact_service import ContactService
from app.services.task_service import TaskService
from app.models.deal import DealStatus, DealStage
from app.models.organization import OrganizationRole
from app.schemas.deal import DealCreate, DealUpdate
from app.schemas.contact import ContactCreate
from app.schemas.task import TaskCreate
from app.repositories.user_repository import UserRepository
from app.repositories.organization_repository import OrganizationRepository
from app.repositories.contact_repository import ContactRepository
from app.repositories.deal_repository import DealRepository



@pytest.mark.asyncio
async def test_deal_status_validation(db_session):
    """Test that won status requires amount > 0"""

    user_repo = UserRepository(db_session)
    org_repo = OrganizationRepository(db_session)
    contact_repo = ContactRepository(db_session)
    deal_repo = DealRepository(db_session)

    from app.services.auth_service import AuthService
    auth_service = AuthService(db_session)

    user = await user_repo.create(
        email="test@example.com",
        hashed_password=auth_service.get_password_hash("password"),
        name="Test User",
    )
    org = await org_repo.create(name="Test Org")
    await org_repo.add_member(org.id, user.id, OrganizationRole.OWNER)
    await db_session.commit()

    contact = await contact_repo.create(
        organization_id=org.id,
        owner_id=user.id,
        name="Test Contact",
    )
    await db_session.commit()

    deal = await deal_repo.create(
        organization_id=org.id,
        contact_id=contact.id,
        owner_id=user.id,
        title="Test Deal",
        amount=Decimal("1000.00"),
        currency="USD",
        status=DealStatus.NEW,
        stage=DealStage.QUALIFICATION,
    )
    await db_session.commit()

    deal_service = DealService(db_session)

    with pytest.raises(Exception):
        await deal_service.update_deal(
            deal.id,
            org.id,
            user.id,
            OrganizationRole.OWNER.value,
            DealUpdate(status=DealStatus.WON, amount=Decimal("0")),
        )

    result = await deal_service.update_deal(
        deal.id,
        org.id,
        user.id,
        OrganizationRole.OWNER.value,
        DealUpdate(status=DealStatus.WON, amount=Decimal("1000.00")),
    )
    assert result.status == DealStatus.WON


@pytest.mark.asyncio
async def test_task_due_date_validation(db_session):
    """Test that task due_date cannot be in the past"""

    user_repo = UserRepository(db_session)
    org_repo = OrganizationRepository(db_session)
    contact_repo = ContactRepository(db_session)
    deal_repo = DealRepository(db_session)

    from app.services.auth_service import AuthService
    auth_service = AuthService(db_session)

    user = await user_repo.create(
        email="test@example.com",
        hashed_password=auth_service.get_password_hash("password"),
        name="Test User",
    )
    org = await org_repo.create(name="Test Org")
    await org_repo.add_member(org.id, user.id, OrganizationRole.OWNER)

    contact = await contact_repo.create(
        organization_id=org.id,
        owner_id=user.id,
        name="Test Contact",
    )

    deal = await deal_repo.create(
        organization_id=org.id,
        contact_id=contact.id,
        owner_id=user.id,
        title="Test Deal",
        amount=Decimal("1000.00"),
        currency="USD",
        status=DealStatus.NEW,
        stage=DealStage.QUALIFICATION,
    )
    await db_session.commit()

    task_service = TaskService(db_session)

    yesterday = date.today() - timedelta(days=1)
    with pytest.raises(Exception):
        await task_service.create_task(
            org.id,
            user.id,
            OrganizationRole.OWNER.value,
            TaskCreate(
                deal_id=deal.id,
                title="Past Task",
                due_date=yesterday,
            ),
        )

    tomorrow = date.today() + timedelta(days=1)
    result = await task_service.create_task(
        org.id,
        user.id,
        OrganizationRole.OWNER.value,
        TaskCreate(
            deal_id=deal.id,
            title="Future Task",
            due_date=tomorrow,
        ),
    )
    assert result.due_date == tomorrow

