from sqlalchemy import String, BigInteger, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from datetime import datetime

from app.models.base import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )
    phone: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        unique=True
    )
    telegram_id: Mapped[int | None] = mapped_column(
        BigInteger,
        unique=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )    
    appointments: Mapped[list["Appointment"]] = relationship(
    back_populates="user"
    )
    