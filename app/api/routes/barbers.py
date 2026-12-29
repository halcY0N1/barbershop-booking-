from fastapi import APIRouter,Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.barber import BarberRepository
from app.schemas.barber import BarberRead
from app.core.database import get_session

router = APIRouter()
@router.get("/barbers",response_model=list[BarberRead])
async def list_barbers(session: AsyncSession = Depends(get_session)):
    Barber_repositore = BarberRepository(session)
    return await Barber_repositore.get_active_with_services()
