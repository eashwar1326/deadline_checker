"""Tests for the bot's messages. Run with: python -m pytest test_bot_messages.py"""

from datetime import datetime

import bot_messages


def set_time(monkeypatch, now):
    """Pretend it is another time."""
    monkeypatch.setattr(bot_messages, "singapore_now", lambda: now)


def test_week_only_shows_my_mods():
    text = bot_messages.week_message(9, ["XX1001"])
    assert text.startswith("Week 9: 10% due")
    assert "XX1001 Quiz 2 (10%)\nDue Fri 19 Mar, 11:59 PM" in text
    assert "XX1003" not in text


def test_empty_week():
    assert bot_messages.week_message(1, ["XX1001"]) == "Week 1: nothing due!"


def test_item_that_is_part_of_another():
    assert "Peer evaluation form (part of another item)" in bot_messages.week_message(10, ["XX1003"])


def test_next_shows_three_with_days_left(monkeypatch):
    set_time(monkeypatch, datetime(2027, 3, 16, 9, 0))
    text = bot_messages.next_message(["XX1001", "XX1002", "XX1003"])
    assert text.count("Due ") == 3
    assert "Tomorrow\nXX1003 Individual Essay (40%)" in text


def test_next_after_the_last_deadline(monkeypatch):
    set_time(monkeypatch, datetime(2027, 6, 1))
    assert bot_messages.next_message(["XX1001"]) == "No more dated deadlines!"
