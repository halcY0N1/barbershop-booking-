import asyncio
from sqlalchemy import text
from app.core.database import SessionLocal
from app.models.service import Service
from app.models.barber import Barber

async def main():
    async with SessionLocal() as session:
        haircut = Service(name="haircut",price=1500,duration_minutes=60)
        beard_trimming = Service(name="beard_trimming",price=1000,duration_minutes=30)
        Aleksandr = Barber(name="ALeksandr",services=[haircut,beard_trimming])
        Konstantin = Barber(name="Konstantin",services=[haircut,beard_trimming])
        session.add_all([haircut,beard_trimming,Aleksandr,Konstantin])
        await session.commit()

asyncio.run(main())