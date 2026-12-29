from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from app.models.appointment import Appointment, BookingStatus
from app.models.barber import Barber

class AppointmentRepository():
    def __init__(self,session: AsyncSession):
        self.session = session
    async def get_by_id(self, appointment_id: int):
        return await self.session.get(Appointment, appointment_id)
    async def list_by_user(self, user_id: int):
        stmt = (
            select(Appointment)
            .where(Appointment.user_id == user_id)
            .order_by(Appointment.start_at)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()
    
    async def get_booked_starts(self, barber_id: int, day_start: datetime, day_end: datetime):
        stmt = (
            select(Appointment.start_at)
            .where(Appointment.barber_id == barber_id, Appointment.start_at >= day_start, Appointment.start_at < day_end , Appointment.status != BookingStatus.CANCELLED)
            .order_by(Appointment.start_at)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()
        
