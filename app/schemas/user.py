from pydantic import BaseModel, ConfigDict

class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    phone: str
    telegram_id: int | None = None
    
class UserCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    full_name: str
    phone: str
    telegram_id: int 
    