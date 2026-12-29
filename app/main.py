from fastapi import FastAPI

from app.schemas.appointment import AppointmentCreate

from app.api.routes.barbers import router as barbers_router
from app.api.routes.appointments import router as appointments_router
from app.api.routes.services import router as services_router
from app.api.routes.users import router as users_router

from app.api.errors import register_exception_handlers

app = FastAPI(
    title="Barbershop Booking API",
    version="0.1.0"
)

register_exception_handlers(app)
app.include_router(barbers_router)
app.include_router(appointments_router)
app.include_router(services_router)
app.include_router(users_router)

@app.get("/")
def root():
    return {"status": "running"}
    


    