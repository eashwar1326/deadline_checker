"""Tests for the calendar file, "Next up" and the 100% check."""

from datetime import datetime

import pytest
from icalendar import Calendar

import app as app_module
from app import app, find_next, group_deadlines, load_data
from review_form import total_weight

ALL_MODS = "mods=XX1001&mods=XX1002&mods=XX1003"


def get_events(address):
    """Download a calendar file and return its events by title."""
    reply = app.test_client().get(address)
    assert reply.content_type.startswith("text/calendar")
    events = Calendar.from_ical(reply.data).walk("VEVENT")
    return {str(event["summary"]): event for event in events}


def next_three(now):
    weeks, undated, outside = group_deadlines(load_data(), ["XX1001", "XX1002", "XX1003"])
    return [(d["name"], d["left"]) for d in find_next(weeks, outside, now)]


# --- Calendar file ---


def test_calendar_has_every_dated_item_and_no_others():
    events = get_events("/calendar.ics?" + ALL_MODS)
    assert len(events) == 16  # 21 items, and 5 have no date.
    assert not any("Final" in title for title in events)


def test_calendar_uses_singapore_time():
    essay = get_events("/calendar.ics?mods=XX1003")["XX1003 Individual Essay (40%)"]
    # 11:59 PM in Singapore is 3:59 PM in UTC.
    assert essay["dtstart"].to_ical() == b"20270317T155900Z"


def test_calendar_only_has_ticked_mods():
    assert len(get_events("/calendar.ics?mods=XX1001")) == 4
    assert len(get_events("/calendar.ics")) == 0


def test_every_event_has_its_own_id():
    events = get_events("/calendar.ics?" + ALL_MODS)
    assert len({str(event["uid"]) for event in events.values()}) == 16


# --- Next up ---


def test_next_up_before_the_semester():
    assert next_three(datetime(2027, 1, 1, 9, 0)) == [
        ("Online Exercise 1", "In 30 days"),
        ("Video 1", "In 32 days"),
        ("Quiz 1", "In 35 days"),
    ]


def test_next_up_says_today_and_tomorrow_and_skips_the_past():
    # 11 AM on 2 Feb is just after Video 1 closed at 10:30 AM.
    assert next_three(datetime(2027, 2, 2, 11, 0))[0] == ("Quiz 1", "In 3 days")
    assert next_three(datetime(2027, 2, 2, 10, 0))[0] == ("Video 1", "Today")
    assert next_three(datetime(2027, 2, 1, 23, 0))[0] == ("Video 1", "Tomorrow")


def test_next_up_after_the_last_deadline():
    assert next_three(datetime(2027, 5, 1)) == []


@pytest.mark.parametrize(
    "now, expected",
    [(datetime(2027, 3, 16), 1), (datetime(2027, 3, 3), 1), (datetime(2027, 1, 1), 0)],
)
def test_this_week_is_marked_once_during_the_semester(monkeypatch, now, expected):
    monkeypatch.setattr(app_module, "singapore_now", lambda: now)
    page = app.test_client().get("/?" + ALL_MODS).text
    assert page.count("This week</span>") == expected


# --- 100% check ---


def test_total_weight_skips_empty_and_wrong_boxes():
    rows = [{"weight": text} for text in ["2.5", "10", "", "abc"]]
    assert total_weight(rows) == 12.5


def test_total_weight_handles_thirds():
    assert total_weight([{"weight": "33.33"}, {"weight": "33.33"}, {"weight": "33.34"}]) == 100


def test_review_page_says_if_weights_reach_100():
    page = app.test_client().post("/upload", data={"outline": "anything"}).text
    assert "The weights add up to 100%." in page


def test_review_page_warns_if_weights_do_not_reach_100():
    data = {"code": "", "title": "", "name": "Quiz", "weight": "40", "due": "", "note": ""}
    page = app.test_client().post("/add", data=data).text
    assert "The weights add up to 40%, not 100%." in page
