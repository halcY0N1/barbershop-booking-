from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from app.models.user import User

from app.core.exceptions import UserAlreadyExists, UserNotFound
from app.repositories.user import UserRepository 

class UserService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.users = UserRepository(session) 

    async def register(self, full_name: str, phone: str, telegram_id: int):
        user = User(full_name = full_name, phone = phone , telegram_id = telegram_id)
        self.session.add(user)
        try:
            await self.session.commit()
        except IntegrityError:
            await self.session.rollback() 
            raise UserAlreadyExists("Такой пользователь уже есть")
        return user
    

    async def get_by_telegram_id(self, telegram_id: int):
        user = await self.users.get_by_telegram_id(telegram_id)
        if user is None:
            raise UserNotFound("Пользователь не найден")
        return user