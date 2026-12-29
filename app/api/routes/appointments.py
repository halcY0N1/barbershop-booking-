from fastapi import APIRouter,Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from datetime import datetime, date

from app.repositories.appointment import AppointmentRepository
from app.schemas.appointment import AppointmentRead, AppointmentCreate
from app.core.database import get_session
from app.services.appointment import AppointmentService
router = APIRouter()
def get_appointment_service(session: AsyncSession = Depends(get_session)) -> AppointmentService:
    return AppointmentService(session)

@router.post("/appointments", response_model=AppointmentRead, status_code=201)
async def create_appointment(
    data: AppointmentCreate,
    service: AppointmentService = Depends(get_appointment_service),
    ):
    appointment = await service.create_appointment(
    user_id=data.user_id,
    barber_id=data.barber_id,
    service_id=data.service_id,
    start_at=data.start_at,
    )
    return appointment
    
@router.post("/appointments/{appointment_id}/cancel", response_model=AppointmentRead)
async def cancel_appointment(
    appointment_id: int,
    user_id: int,
    service: AppointmentService = Depends(get_appointment_service),
    ):
    return await service.cancel_appointment(appointment_id, user_id)
    
@router.get("/appointments/{appointment_id}",response_model=AppointmentRead)
async def get_appointment(appointment_id: int, session: AsyncSession = Depends(get_session)):
    appointment_repository = AppointmentRepository(session)
    appointment = await appointment_repository.get_by_id(appointment_id) 
    if appointment is None:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return appointment

@router.get("/appointments",response_model=list[AppointmentRead])
async def list_appointments(user_id: int, session: AsyncSession = Depends(get_session)):
    appointment_repository = AppointmentRepository(session)
    return await appointment_repository.list_by_user(user_id)

@router.get("/barbers/{barber_id}/slots", response_model=list[datetime])
async def get_free_slots(
    barber_id: int,
    day: date,
    service: AppointmentService = Depends(get_appointment_service),
    ):
    return await service.get_free_slots(barber_id=barber_id, day=day)