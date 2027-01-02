"""Tests for reminders. Run with: python -m pytest test_bot_reminders.py"""

from datetime import date, datetime

import pytest

import bot_messages
import bot_reminders
import bot_storage


class PretendBot:
    """Remembers who was messaged, instead of using Telegram."""

    def __init__(self):
        self.sent_to = []
        self.broken_for = None

    def send_message(self, chat_id, text):
        if chat_id == self.broken_for:
            raise OSError("no internet")
        self.sent_to.append(chat_id)


@pytest.fixture
def bot(tmp_path, monkeypatch):
    """A pretend bot with two people. Both essays are due on 17 March."""
    monkeypatch.setattr(bot_storage, "DATABASE", tmp_path / "test.db")
    bot_storage.toggle_mod(1111, "XX1003")
    bot_storage.toggle_mod(2222, "XX1003")
    return PretendBot()


def test_reminder_is_for_1_and_7_days_before():
    assert "Due tomorrow!" in bot_messages.reminder_message(["XX1003"], date(2027, 3, 16))
    assert "Due in a week" in bot_messages.reminder_message(["XX1003"], date(2027, 3, 10))
    assert bot_messages.reminder_message(["XX1003"], date(2027, 3, 15)) is None


def test_demo_shows_the_next_deadline(monkeypatch):
    monkeypatch.setattr(bot_messages, "singapore_now", lambda: datetime(2027, 3, 1))
    text = bot_messages.demo_message(["XX1003"])
    assert "Tue 16 Mar" in text
    assert "Individual Essay" in text


def test_nothing_is_sent_before_9_am(bot):
    bot_reminders.send_reminders(bot, datetime(2027, 3, 16, 8, 59))
    assert bot.sent_to == []


def test_each_person_is_reminded_once_a_day(bot):
    bot_reminders.send_reminders(bot, datetime(2027, 3, 16, 9, 0))
    bot_reminders.send_reminders(bot, datetime(2027, 3, 16, 9, 10))
    assert sorted(bot.sent_to) == [1111, 2222]


def test_nothing_is_sent_when_nothing_is_due(bot):
    bot_reminders.send_reminders(bot, datetime(2027, 3, 15, 9, 0))
    assert bot.sent_to == []


def test_one_failure_does_not_stop_the_others_and_is_tried_again(bot):
    bot.broken_for = 1111
    bot_reminders.send_reminders(bot, datetime(2027, 3, 16, 9, 0))
    assert bot.sent_to == [2222]

    bot.broken_for = None
    bot_reminders.send_reminders(bot, datetime(2027, 3, 16, 9, 10))
    assert bot.sent_to == [2222, 1111]
