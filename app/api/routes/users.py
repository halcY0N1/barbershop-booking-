from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.schemas.user import UserCreate, UserRead
from app.services.user import UserService

router = APIRouter()


def get_user_service(session: AsyncSession = Depends(get_session)) -> UserService:
    return UserService(session)


@router.post("/users", response_model=UserRead, status_code=201)
async def create_user(
    data: UserCreate,
    service: UserService = Depends(get_user_service),
):
    return await service.register(
        full_name=data.full_name,
        phone=data.phone,
        telegram_id=data.telegram_id,
    )


@router.get("/users/by-telegram/{telegram_id}", response_model=UserRead)
async def get_user_by_telegram(
    telegram_id: int,
    service: UserService = Depends(get_user_service),
):
    return await service.get_by_telegram_id(telegram_id)