"""Server (VPS) payment reminder: who gets it and on which day.

The VPS is paid monthly and expires on PAYMENT_DAY. If it is not extended the
bot stops, so the admins and the developer are reminded one day before.
"""
import calendar
from datetime import date, timedelta

from config import ADMIN_IDS, DEVELOPER_ID, PAYMENT_DAY


def payment_date_in_month(year: int, month: int, payment_day: int = PAYMENT_DAY) -> date:
    """Payment day in the given month, clamped to the month's last day."""
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(payment_day, last_day))


def payment_due_tomorrow(today: date, payment_day: int = PAYMENT_DAY) -> date | None:
    """Return tomorrow's date if it is the payment day, otherwise None."""
    tomorrow = today + timedelta(days=1)
    if tomorrow == payment_date_in_month(tomorrow.year, tomorrow.month, payment_day):
        return tomorrow
    return None


def payment_recipients() -> list[int]:
    """Admins plus the developer, without duplicates."""
    recipients = set(ADMIN_IDS)
    if DEVELOPER_ID:
        recipients.add(DEVELOPER_ID)
    return sorted(recipients)
