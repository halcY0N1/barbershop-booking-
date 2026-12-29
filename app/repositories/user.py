from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User
class UserRepository():
    def __init__(self,session: AsyncSession):
        self.session = session
    async def get_by_id(self, user_id: int):
        return await self.session.get(User, user_id)
    async def get_by_telegram_id(self, telegram_id: int):
        stmt = select(User).where(User.telegram_id == telegram_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()