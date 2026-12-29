class AppError(Exception):
    pass

class BarberNotFound(AppError):
    pass
class ServiceNotOffered(AppError):
    pass

class InvalidStartTime(AppError):
    pass

class SlotAlreadyTaken(AppError):
    pass

class UserNotFound(AppError):
    pass

class CancellationTooLate(AppError):
    pass

class AppointmentNotFound(AppError):
    pass 

class AppointmentAlreadyCancelled(AppError):
    pass

class UserAlreadyExists(AppError):
    pass