from typing import List, Optional
from datetime import date
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_

from app.models.task import Task
from app.repositories.base import BaseRepository


class TaskRepository(BaseRepository[Task]):
    def __init__(self, session: AsyncSession):
        super().__init__(Task, session)

    async def search(
        self,
        deal_id: Optional[int] = None,
        only_open: Optional[bool] = None,
        due_before: Optional[date] = None,
        due_after: Optional[date] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Task]:
        query = select(Task)

        if deal_id:
            query = query.where(Task.deal_id == deal_id)

        if only_open is not None:
            query = query.where(Task.is_done == (not only_open))

        if due_before:
            query = query.where(Task.due_date <= due_before)

        if due_after:
            query = query.where(Task.due_date >= due_after)

        query = query.offset(skip).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

