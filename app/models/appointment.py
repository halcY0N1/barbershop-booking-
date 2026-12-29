from datetime import datetime
from decimal import Decimal
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Numeric, String, text, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

import enum

from app.models.base import Base

class BookingStatus(str, enum.Enum):
    BOOKED = "booked"
    CANCELLED = "cancelled"

class Appointment(Base):
    __table_args__ = (
        Index("uq_appointments_barber_start_active", "barber_id", "start_at", unique=True, postgresql_where=text("status != 'cancelled'")),
        CheckConstraint("end_at > start_at", name="end_after_start"),
    )
    __tablename__ = "appointments"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )
    barber_id: Mapped[int] = mapped_column(
        ForeignKey("barbers.id"),
        nullable=False
    )
    service_id: Mapped[int] = mapped_column(
        ForeignKey("services.id"),
        nullable=False,
        index=True
    ) 
    start_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
    end_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
    price_at_booking: Mapped[Decimal] = mapped_column(
        Numeric(10,2),
        nullable=False
    )
    status: Mapped[BookingStatus] = mapped_column(
    Enum(
        BookingStatus,
        name="booking_status",
        native_enum=False,
        create_constraint=True,
        values_callable=lambda e: [x.value for x in e],
    ),
    default=BookingStatus.BOOKED,
    nullable=False,
    )
    user: Mapped["User"] = relationship(
    back_populates="appointments"
    )
    barber: Mapped["Barber"] = relationship(
    back_populates="appointments"
    )
    service: Mapped["Service"] = relationship(
    back_populates="appointments"
    )
    