from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession


from app.core.database import get_session
from app.repositories.service import ServiceRepository
from app.schemas.barber import ServiceRead

router = APIRouter()
@router.get("/services", response_model=list[ServiceRead])
async def list_services(session: AsyncSession = Depends(get_session)):
    service_repository = ServiceRepository(session)
    return await service_repository.get_active_services()
