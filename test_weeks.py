"""Tests for get_teaching_week. Run them with: python -m pytest"""

from datetime import date

from weeks import get_teaching_week

WEEK_1_MONDAY = date(2027, 1, 11)
RECESS_MONDAY = date(2027, 3, 1)


def week_of(due_date):
    """Shortcut so each test only has to give the due date."""
    return get_teaching_week(due_date, WEEK_1_MONDAY, RECESS_MONDAY)


def test_week_1_runs_monday_to_sunday():
    assert week_of(date(2027, 1, 11)) == 1
    assert week_of(date(2027, 1, 17)) == 1


def test_next_monday_starts_week_2():
    assert week_of(date(2027, 1, 18)) == 2


def test_week_7_ends_the_day_before_recess():
    assert week_of(date(2027, 2, 23)) == 7
    assert week_of(date(2027, 2, 28)) == 7


def test_recess_week():
    assert week_of(date(2027, 3, 1)) == "recess"
    assert week_of(date(2027, 3, 7)) == "recess"


def test_week_8_starts_after_recess():
    assert week_of(date(2027, 3, 8)) == 8
    assert week_of(date(2027, 3, 9)) == 8


def test_essay_new_date_is_in_week_9():
    assert week_of(date(2027, 3, 17)) == 9


def test_week_13_is_the_last_week():
    assert week_of(date(2027, 4, 12)) == 13
    assert week_of(date(2027, 4, 18)) == 13


def test_dates_outside_the_semester():
    assert week_of(date(2027, 1, 10)) is None
    assert week_of(date(2027, 4, 19)) is None
