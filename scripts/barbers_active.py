import asyncio
from app.repositories.barber import BarberRepository
from app.core.database import SessionLocal


async def main():
    async with SessionLocal() as session:
        repo = BarberRepository(session)
        barbers = await repo.get_active_with_services()
        for b in barbers:
            print(b.name, [s.name for s in b.services])
        await session.commit()

asyncio.run(main())