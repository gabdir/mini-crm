from typing import Optional
from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, get_current_organization
from app.services.task_service import TaskService
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse, TaskListResponse
from app.models.user import User

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskResponse, status_code=201)
async def create_task(
    data: TaskCreate,
    current_user: User = Depends(get_current_user),
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, user_role = org_context
    task_service = TaskService(db)
    return await task_service.create_task(organization_id, current_user.id, user_role, data)


@router.get("", response_model=TaskListResponse)
async def get_tasks(
    deal_id: Optional[int] = Query(None),
    only_open: Optional[bool] = Query(None),
    due_before: Optional[date] = Query(None),
    due_after: Optional[date] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, _ = org_context
    task_service = TaskService(db)
    return await task_service.get_tasks(
        organization_id=organization_id,
        deal_id=deal_id,
        only_open=only_open,
        due_before=due_before,
        due_after=due_after,
        page=page,
        page_size=page_size,
    )


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, _ = org_context
    task_service = TaskService(db)
    return await task_service.get_task(task_id, organization_id)


@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    data: TaskUpdate,
    org_context: tuple[int, str] = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db),
):
    organization_id, _ = org_context
    task_service = TaskService(db)
    return await task_service.update_task(task_id, organization_id, data)

