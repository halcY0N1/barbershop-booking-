from datetime import datetime, timedelta, timezone, date

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import BarberNotFound, ServiceNotOffered, UserNotFound, SlotAlreadyTaken, AppointmentNotFound, AppointmentAlreadyCancelled, CancellationTooLate
from app.repositories.appointment import AppointmentRepository
from app.repositories.barber import BarberRepository
from app.repositories.user import UserRepository
from app.models.appointment import Appointment, BookingStatus
from app.services.rules import validate_start_time,can_cancel, generate_day_slots
from app.core.constants import WORK_START_HOUR, WORK_END_HOUR, SHOP_TZ


class AppointmentService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.barbers = BarberRepository(session)
        self.users = UserRepository(session)
        self.appointments = AppointmentRepository(session)
    async def create_appointment(self, user_id, barber_id, service_id, start_at, now=None):
        if now is None:
            now = datetime.now(timezone.utc)
        validate_start_time(start_at, now)

        barber = await self.barbers.get_by_id_with_services(barber_id)
        if not barber or not barber.is_active:
            raise BarberNotFound("Барбер не найден или не активен")
        service = next((s for s in barber.services if s.id == service_id and s.is_active), None)
        if not service:
            raise ServiceNotOffered("Нет предложенной услуги у барбера")
        user = await self.users.get_by_id(user_id)
        if not user:
            raise UserNotFound("Пользователь не найден")
        end_at = start_at + timedelta(minutes=service.duration_minutes)
        price_at_booking = service.price
        new_appointment = Appointment(
        user_id=user_id, barber_id=barber_id, service_id=service_id,
        start_at=start_at, end_at=end_at, price_at_booking=price_at_booking,
        )
        self.session.add(new_appointment)
        try:
            await self.session.commit()
        except IntegrityError as e:
            await self.session.rollback()
            if "uq_appointments_barber_start_active" in str(e.orig):
               raise SlotAlreadyTaken("Cлот уже занят") from e
            raise 
        return new_appointment
    async def cancel_appointment(self, appointment_id: int, user_id: int, now=None):
        if now is None:
            now = datetime.now(timezone.utc)

        appointment = await self.appointments.get_by_id(appointment_id)
        
        if appointment is None or appointment.user_id != user_id:
            raise AppointmentNotFound("Запись не найдена")
        if appointment.status == BookingStatus.CANCELLED:
            raise AppointmentAlreadyCancelled("Запись уже отменена")
        if not can_cancel(appointment.start_at, now):
            raise CancellationTooLate("Отмена возможна не позднее чем за 24 часа до записи")
        appointment.status = BookingStatus.CANCELLED
        await self.session.commit()
        return appointment
    async def get_free_slots(self, barber_id: int, day: date, now=None) -> list[datetime]:
        barber = await self.barbers.get_by_id(barber_id)
        if now is None:
            now = datetime.now(timezone.utc)
        if not barber or not barber.is_active:
            raise BarberNotFound("Барбер не найден или не активен")
        slots = generate_day_slots(day, SHOP_TZ, WORK_START_HOUR, WORK_END_HOUR)
        day_start = slots[0] 
        day_end = slots[-1] + timedelta(hours=1)
        booked = await self.appointments.get_booked_starts(barber_id, day_start, day_end)
        booked_set = set(booked)
        free = []
        for slot in slots:
            if slot not in booked_set and slot > now:  
                free.append(slot)
        return free
        
                   