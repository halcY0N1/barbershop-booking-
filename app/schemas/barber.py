from pydantic import BaseModel, ConfigDict
from decimal import Decimal

class ServiceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    price: Decimal
    duration_minutes: int

class BarberRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str 
    services: list[ServiceRead]
