from typing import Optional
from fastapi import Depends, HTTPException, Header, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.auth_service import AuthService
from app.services.organization_service import OrganizationService
from app.models.user import User
from app.models.organization import OrganizationRole


async def get_current_user(
    authorization: str = Header(..., description="Bearer token"),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication scheme",
        )

    token = authorization.split(" ")[1]
    auth_service = AuthService(db)
    user = await auth_service.get_current_user(token)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )

    return user


async def get_current_organization(
    x_organization_id: str = Header(..., alias="X-Organization-Id"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> tuple[int, str]:
    """Returns (organization_id, user_role)"""
    try:
        org_id = int(x_organization_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid organization ID",
        )
    org_service = OrganizationService(db)
    role = await org_service.get_user_role(org_id, current_user.id)

    if not role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not a member of this organization",
        )

    return org_id, role


def require_role(allowed_roles: list[str]):
    """Dependency factory for role-based access control"""

    async def role_checker(
        org_context: tuple[int, str] = Depends(get_current_organization),
    ) -> tuple[int, str]:
        organization_id, user_role = org_context

        if user_role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )

        return organization_id, user_role

    return role_checker

