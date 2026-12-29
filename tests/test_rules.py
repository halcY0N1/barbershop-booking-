import pytest
from datetime import datetime, timedelta, timezone, date 

from app.core.exceptions import InvalidStartTime
from app.services.rules import can_cancel, validate_start_time
from app.services.rules import generate_day_slots

from zoneinfo import ZoneInfo 


NOW = datetime(2026, 11, 23, 12, 0, tzinfo=timezone.utc)


def test_naive_start_raises():
    naive = datetime(2026, 11, 25, 12, 0)
    with pytest.raises(InvalidStartTime):
        can_cancel(naive, NOW)


def test_cancel_allowed_25h_before():
    assert can_cancel(NOW + timedelta(hours=25), NOW) is True


def test_cancel_denied_23h_before():
    assert can_cancel(NOW + timedelta(hours=23), NOW) is False


def test_cancel_allowed_exactly_24h():
    assert can_cancel(NOW + timedelta(hours=24), NOW) is True

def test_validate_naive_raises():
    naive = datetime(2026, 11, 25, 12, 0)
    with pytest.raises(InvalidStartTime):
            validate_start_time(naive, NOW)

def test_validate_past_raises():
    with pytest.raises(InvalidStartTime, match="будущем"):
        validate_start_time(NOW - timedelta(hours=1),NOW)

def test_validate_not_whole_hour_raises():
    with pytest.raises(InvalidStartTime, match="целый час"):
        validate_start_time(NOW + timedelta(days=1, minutes=30),NOW)
        
def test_validate_ok():
    validate_start_time(NOW + timedelta(days=1), NOW)
    
def test_validate_other_timezone_ok():
    aware = datetime(2026, 11, 24, 13, 30, tzinfo=timezone(timedelta(hours=5, minutes=30)))
    validate_start_time(aware, NOW)

@pytest.fixture
def slots():
    moscow_tz = ZoneInfo("Europe/Moscow")
    return generate_day_slots(date(2026, 12, 20), moscow_tz, 10, 20)

def test_count_correct(slots):
    assert len(slots) == 10
    
def test_correct_first_slot(slots):
    assert slots[0] == datetime(2026,12,20,7,0, tzinfo=timezone.utc)
    
def test_validate_slots(slots):
    before_day = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
    for slot in slots:
        validate_start_time(slot, before_day)