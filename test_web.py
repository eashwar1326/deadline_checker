"""Tests for the online version, with no real messages sent."""

import json
from datetime import datetime

import pytest

import bot_storage
import web

SECRET = {"X-Telegram-Bot-Api-Secret-Token": "test-secret"}


@pytest.fixture
def replies(tmp_path, monkeypatch):
    """Catch everything the bot tries to send."""
    sent = []
    monkeypatch.setattr(bot_storage, "DATABASE", tmp_path / "test.db")
    monkeypatch.setattr(web.bot, "reply_to", lambda message, text: sent.append(text))
    monkeypatch.setattr(
        web.bot, "send_message", lambda chat_id, text, **extra: sent.append(text)
    )
    monkeypatch.setattr(web.bot, "edit_message_reply_markup", lambda *a, **k: None)
    monkeypatch.setattr(web.bot, "answer_callback_query", lambda *a, **k: None)
    return sent


PERSON = {"id": 1111, "is_bot": False, "first_name": "Test"}
CHAT = {"id": 1111, "type": "private"}


def send(text, headers=SECRET):
    """Send the website what Telegram would send for a message."""
    command = {"type": "bot_command", "offset": 0, "length": len(text.split()[0])}
    message = {
        "message_id": 1, "date": 0, "chat": CHAT, "from": PERSON,
        "text": text, "entities": [command],
    }
    update = {"update_id": 1, "message": message}
    return web.app.test_client().post("/telegram", data=json.dumps(update), headers=headers)


def tap(code):
    """Send the website what Telegram would send for a button tap."""
    message = {"message_id": 1, "date": 0, "chat": CHAT, "text": "Tap your mods:"}
    call = {"id": "1", "from": PERSON, "chat_instance": "1", "data": code, "message": message}
    update = {"update_id": 2, "callback_query": call}
    return web.app.test_client().post("/telegram", data=json.dumps(update), headers=SECRET)


def test_pick_a_mod_then_ask_for_a_week(replies):
    send("/week 9")
    assert "Pick your mods first" in replies[-1]
    assert tap("XX1001").status_code == 200
    send("/week 9")
    assert replies[-1].startswith("Week 9: 10% due")


def test_messages_without_the_secret_are_refused(replies):
    assert send("/week 9", headers={}).status_code == 403
    wrong = {"X-Telegram-Bot-Api-Secret-Token": "wrong"}
    assert send("/week 9", headers=wrong).status_code == 403
    assert replies == []


def test_an_error_still_answers_ok(replies, monkeypatch):
    def broken(message, text):
        raise OSError("no internet")

    monkeypatch.setattr(web.bot, "reply_to", broken)
    assert send("/start").status_code == 200


def test_timer_sends_reminders_only_with_the_secret(replies, monkeypatch):
    tap("XX1003")
    monkeypatch.setattr(web, "singapore_now", lambda: datetime(2027, 3, 16, 9, 5))
    browser = web.app.test_client()

    assert browser.post("/remind").status_code == 403
    assert replies == []

    browser.post("/remind", headers={"X-Reminder-Secret": "test-secret"})
    browser.post("/remind", headers={"X-Reminder-Secret": "test-secret"})
    assert len(replies) == 1
    assert "Individual Essay" in replies[0]


def test_website_still_works():
    assert web.app.test_client().get("/?mods=XX1001").status_code == 200
