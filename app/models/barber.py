from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.barber_service import barber_services

class Barber(Base):
    __tablename__ = "barbers"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )
    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False
    )
    services: Mapped[list["Service"]] = relationship(
        secondary=barber_services,
        back_populates="barbers"
    )
    appointments: Mapped[list["Appointment"]] = relationship(
    back_populates="barber"
    )
    
    