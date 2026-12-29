from decimal import Decimal
from sqlalchemy import String, Numeric, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.barber_service import barber_services



class Service(Base):
    __table_args__ = (
        CheckConstraint("duration_minutes > 0", name="duration_positive"),
        CheckConstraint("price >= 0", name="price_real")        
    )
    __tablename__ = "services"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
        )
    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
        )
    duration_minutes: Mapped[int] = mapped_column(
        nullable=False
        )
    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False
        )
    barbers: Mapped[list["Barber"]] = relationship(
        secondary=barber_services,
        back_populates="services"
        )
    appointments: Mapped[list["Appointment"]] = relationship(
    back_populates="service"
    )