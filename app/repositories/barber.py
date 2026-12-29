from sqlalchemy import select
from sqlalchemy.orm import selectinload 
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.barber import Barber

class BarberRepository():
    def __init__(self,session: AsyncSession):
        self.session = session
    async def get_by_id(self, barber_id: int):
            return await self.session.get(Barber, barber_id)
    async def get_by_id_with_services(self, barber_id: int):
        return await self.session.get(
            Barber, barber_id, options=[selectinload(Barber.services)]
        )
    async def get_active_with_services(self):
        stmt = (
            select(Barber)
            .where(Barber.is_active.is_(True))
            .options(selectinload(Barber.services))
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

