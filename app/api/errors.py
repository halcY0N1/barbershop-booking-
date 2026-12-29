from fastapi import Request
from fastapi.responses import JSONResponse
from app.core.exceptions import SlotAlreadyTaken, BarberNotFound, UserNotFound, InvalidStartTime, ServiceNotOffered, AppointmentNotFound, AppointmentAlreadyCancelled, CancellationTooLate, UserAlreadyExists

def register_exception_handlers(app):
    
    @app.exception_handler(SlotAlreadyTaken)
    async def slot_taken_handler(request: Request, exc: SlotAlreadyTaken):
        return JSONResponse(status_code=409, content={"detail": str(exc)})
    
    @app.exception_handler(BarberNotFound)
    async def barber_not_found_handler(request: Request, exc: BarberNotFound):
        return JSONResponse(status_code=404, content={"detail": str(exc)})
    
    @app.exception_handler(UserNotFound)
    async def user_not_found_handler(request: Request, exc: UserNotFound):
        return JSONResponse(status_code=404, content={"detail": str(exc)})
    
    @app.exception_handler(InvalidStartTime)
    async def invalid_start_time_handler(request: Request, exc: InvalidStartTime):
        return JSONResponse(status_code=422, content={"detail": str(exc)})
    
    @app.exception_handler(ServiceNotOffered)
    async def service_not_offered_handler(request: Request, exc: ServiceNotOffered):
        return JSONResponse(status_code=422, content={"detail": str(exc)})
    
    @app.exception_handler(AppointmentNotFound)
    async def appointment_not_found_handler(request: Request, exc: AppointmentNotFound):
        return JSONResponse(status_code=404, content={"detail": str(exc)})
    
    @app.exception_handler(AppointmentAlreadyCancelled)
    async def appointment_already_cancelled_handler(request: Request, exc: AppointmentAlreadyCancelled):
        return JSONResponse(status_code=409, content={"detail": str(exc)})
    
    @app.exception_handler(CancellationTooLate)
    async def service_not_offered_handler(request: Request, exc: CancellationTooLate):
        return JSONResponse(status_code=409, content={"detail": str(exc)})
    
    @app.exception_handler(UserAlreadyExists)
    async def user_already_exist_handler(request: Request, exc: UserAlreadyExists):
        return JSONResponse(status_code=409, content={"detail": str(exc)})