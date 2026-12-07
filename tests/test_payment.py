from datetime import date

import messages
from payment import payment_due_tomorrow, payment_recipients


def test_due_only_the_day_before():
    assert payment_due_tomorrow(date(2026, 12, 18), 19) == date(2026, 12, 19)
    assert payment_due_tomorrow(date(2026, 12, 17), 19) is None
    assert payment_due_tomorrow(date(2026, 12, 19), 19) is None


def test_due_across_month_and_year_boundary():
    assert payment_due_tomorrow(date(2026, 12, 31), 1) == date(2027, 1, 1)


def test_payment_day_clamped_to_short_month():
    assert payment_due_tomorrow(date(2027, 2, 27), 31) == date(2027, 2, 28)
    assert payment_due_tomorrow(date(2027, 3, 30), 31) == date(2027, 3, 31)


def test_recipients_are_admins_and_developer_without_duplicates():
    assert payment_recipients() == [1, 999]


def test_payment_reminder_shows_date():
    assert "19.12.2026" in messages.payment_reminder(date(2026, 12, 19))
