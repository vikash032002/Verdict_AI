from __future__ import annotations

from datetime import date, timedelta


def calculate_working_days_remaining(deadline_date: date | None, today: date | None = None) -> int | None:
    if deadline_date is None:
        return None
    if today is None:
        today = date.today()
    if deadline_date < today:
        return 0

    days = 0
    cur = today
    while cur <= deadline_date:
        # Hackathon shortcut: exclude Sundays only (Indian govt often treats Sundays as non-working).
        if cur.weekday() != 6:
            days += 1
        cur += timedelta(days=1)
    return max(days - 1, 0)  # exclude "today" as elapsed

