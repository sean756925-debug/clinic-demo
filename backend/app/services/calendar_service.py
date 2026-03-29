"""
Core business logic:
- 滿月 (full moon) date calculation
- 8-week calendar window generation
"""
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta

DAY_OF_WEEK_ZH = {
    "Monday": "週一",
    "Tuesday": "週二",
    "Wednesday": "週三",
    "Thursday": "週四",
    "Friday": "週五",
    "Saturday": "週六",
    "Sunday": "週日",
}


def calculate_full_moon_date(birth_date: date) -> date:
    """
    Calculate 滿月 date = exactly 1 calendar month after birth.
    Uses dateutil.relativedelta to correctly handle month-end edge cases
    (e.g. Jan 31 → Feb 28, not March 3).
    """
    return birth_date + relativedelta(months=1)


def generate_8_week_dates(full_moon_date: date) -> list[list[date]]:
    """
    Returns 8 weeks of dates starting from full_moon_date.
    Each inner list contains 7 consecutive dates (Mon-Sun relative to full_moon_date's week).

    Week 1 starts on full_moon_date itself. We don't align to Monday —
    each week is exactly 7 days after the previous week starts.
    """
    weeks: list[list[date]] = []
    for week_idx in range(8):
        week_start = full_moon_date + timedelta(weeks=week_idx)
        week_days = [week_start + timedelta(days=d) for d in range(7)]
        weeks.append(week_days)
    return weeks


def get_week_number(appointment_date: date, full_moon_date: date) -> int:
    """Return which week (1-8) an appointment_date falls in relative to full_moon_date."""
    delta = (appointment_date - full_moon_date).days
    return (delta // 7) + 1


def is_within_calendar_window(appointment_date: date, full_moon_date: date) -> bool:
    """Check if a date falls within the 8-week window."""
    delta = (appointment_date - full_moon_date).days
    return 0 <= delta < 56  # 8 * 7 = 56 days
