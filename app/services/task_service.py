from typing import List, Optional
from datetime import date, datetime
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from app.repositories.task_repository import TaskRepository
from app.repositories.deal_repository import DealRepository
from app.repositories.activity_repository import ActivityRepository
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse, TaskListResponse
from app.models.organization import OrganizationRole


class TaskService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.task_repo = TaskRepository(session)
        self.deal_repo = DealRepository(session)
        self.activity_repo = ActivityRepository(session)

    async def create_task(
        self, organization_id: int, user_id: int, user_role: str, data: TaskCreate
    ) -> TaskResponse:
        deal = await self.deal_repo.get_by_id(data.deal_id)
        if not deal or deal.organization_id != organization_id:
            raise HTTPException(status_code=404, detail="Deal not found")

        if user_role == OrganizationRole.MEMBER.value and deal.owner_id != user_id:
            raise HTTPException(
                status_code=403, detail="Cannot create task for another user's deal"
            )

        if data.due_date < date.today():
            raise HTTPException(
                status_code=400, detail="due_date cannot be in the past"
            )

        task = await self.task_repo.create(
            deal_id=data.deal_id,
            title=data.title,
            description=data.description,
            due_date=data.due_date,
            is_done=False,
        )
        await self.session.commit()

        await self.activity_repo.create(
            deal_id=data.deal_id,
            author_id=user_id,
            type="task_created",
            payload={"task_id": task.id, "title": task.title},
        )
        await self.session.commit()

        return TaskResponse.model_validate(task)

    async def get_tasks(
        self,
        organization_id: int,
        deal_id: Optional[int] = None,
        only_open: Optional[bool] = None,
        due_before: Optional[date] = None,
        due_after: Optional[date] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> TaskListResponse:
        if deal_id:
            deal = await self.deal_repo.get_by_id(deal_id)
            if not deal or deal.organization_id != organization_id:
                raise HTTPException(status_code=404, detail="Deal not found")

        skip = (page - 1) * page_size
        tasks = await self.task_repo.search(
            deal_id=deal_id,
            only_open=only_open,
            due_before=due_before,
            due_after=due_after,
            skip=skip,
            limit=page_size,
        )

        if deal_id is None:
            filtered_tasks = []
            for task in tasks:
                deal = await self.deal_repo.get_by_id(task.deal_id)
                if deal and deal.organization_id == organization_id:
                    filtered_tasks.append(task)
            tasks = filtered_tasks

        total = len(tasks)

        return TaskListResponse(
            items=[TaskResponse.model_validate(t) for t in tasks],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_task(self, task_id: int, organization_id: int) -> TaskResponse:
        task = await self.task_repo.get_by_id(task_id)
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")

        deal = await self.deal_repo.get_by_id(task.deal_id)
        if not deal or deal.organization_id != organization_id:
            raise HTTPException(status_code=404, detail="Task not found")

        return TaskResponse.model_validate(task)

    async def update_task(
        self, task_id: int, organization_id: int, data: TaskUpdate
    ) -> TaskResponse:
        task = await self.task_repo.get_by_id(task_id)
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")

        deal = await self.deal_repo.get_by_id(task.deal_id)
        if not deal or deal.organization_id != organization_id:
            raise HTTPException(status_code=404, detail="Task not found")

        update_data = {}
        if data.title is not None:
            update_data["title"] = data.title
        if data.description is not None:
            update_data["description"] = data.description
        if data.is_done is not None:
            update_data["is_done"] = data.is_done
        if data.due_date is not None:
            if data.due_date < date.today():
                raise HTTPException(
                    status_code=400, detail="due_date cannot be in the past"
                )
            update_data["due_date"] = data.due_date

        if update_data:
            await self.task_repo.update(task_id, **update_data)
            await self.session.commit()
            task = await self.task_repo.get_by_id(task_id)

        return TaskResponse.model_validate(task)

