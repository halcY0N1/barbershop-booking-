from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload 

from app.models.service import Service


class ServiceRepository():
    def __init__(self, session: AsyncSession):
        self.session = session
    async def get_by_id(self, service_id: int):
        return await self.session.get(Service, service_id)
    async def get_active_services(self):
            stmt = (
                select(Service)
                .where(Service.is_active.is_(True))
                .options(selectinload(Service.barbers))
            )
            result = await self.session.execute(stmt)
            return result.scalars().all()