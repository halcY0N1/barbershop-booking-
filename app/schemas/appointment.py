from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from decimal import Decimal

from app.models.appointment import BookingStatus

class AppointmentCreate(BaseModel):
    user_id: int = Field(gt=0)
    barber_id: int = Field(gt=0)
    service_id: int = Field(gt=0)
    start_at: datetime 
    
class AppointmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    barber_id: int
    service_id: int
    start_at: datetime
    end_at: datetime
    price_at_booking: Decimal
    status: BookingStatus