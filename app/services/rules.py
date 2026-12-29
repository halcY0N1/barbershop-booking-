
from datetime import datetime, timedelta, timezone, date 
from zoneinfo import ZoneInfo

from app.core.exceptions import InvalidStartTime


def can_cancel(start_at: datetime, now: datetime) -> bool:
    # now приходит снаружи: в тесте мы сами задаём «сейчас».
    # Ровно за 24 часа отмена ещё разрешена (>=).
    if start_at.tzinfo is None:
        raise InvalidStartTime
    return start_at - now >= timedelta(hours=24)

def validate_start_time(start_at: datetime, now: datetime) -> None:
    if start_at.tzinfo is None:
        raise InvalidStartTime('время без часового пояса')
    if start_at <= now: 
        raise InvalidStartTime('время должно быть в будущем')
    utc = start_at.astimezone(timezone.utc) 

    if utc.minute != 0 or utc.second != 0 or utc.microsecond != 0:                
        raise InvalidStartTime('время должно быть на целый час') 

def generate_day_slots(day: date, tz: ZoneInfo, start_hour: int, end_hour: int) -> list[datetime]:
    slots_sp = []
    for hour in range(start_hour, end_hour):
        local_dt = datetime(day.year, day.month, day.day, hour, tzinfo=tz)
        
        slots = local_dt.astimezone(timezone.utc)
        
        slots_sp.append(slots)
    return slots_sp
        