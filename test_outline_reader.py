"""Tests for the outline reader, using a pretend AI. Run: python -m pytest"""

import groq
import httpx
import pytest

import outline_reader
from app import app, load_data

REQUEST = httpx.Request("POST", "https://example.com")


@pytest.fixture
def pretend_ai(monkeypatch):
    """Choose what the AI "replies". An exception is raised instead."""
    monkeypatch.setenv("GROQ_API_KEY", "not-a-real-key")

    def set_reply(reply):
        def fake_ask_groq(text, calendar):
            if isinstance(reply, Exception):
                raise reply
            return reply

        monkeypatch.setattr(outline_reader, "ask_groq", fake_ask_groq)

    return set_reply


def mod_with(due="2027-02-05T23:59"):
    item = {"name": "Quiz 9", "weight": 10, "due": due, "note": None}
    return {"code": "XX1009", "title": "Test Mod", "items": [item]}


def upload(**extra):
    data = {"outline": "my outline text", **extra}
    return app.test_client().post("/upload", data=data).text


def test_calendar_given_to_the_ai():
    lines = outline_reader.calendar_text(load_data()["calendar"]).split("\n")
    assert len(lines) == 14
    assert lines[0].startswith("Week 1: Mon 2027-01-11")
    assert lines[6].endswith("Sun 2027-02-28")
    assert lines[7].startswith("Recess: Mon 2027-03-01")
    assert lines[8].startswith("Week 8: Mon 2027-03-08")
    assert lines[13].startswith("Week 13: Mon 2027-04-12")


def test_ai_answer_is_shown_with_a_warning(pretend_ai):
    pretend_ai(mod_with())
    page = upload()
    assert "Quiz 9" in page
    assert "AI read this outline and can make mistakes" in page
    assert "saved example" not in page


def test_bad_date_from_the_ai_is_left_empty(pretend_ai):
    pretend_ai(mod_with(due="next Friday"))
    mod, is_example = outline_reader.read_outline("text", {})
    assert mod["items"][0]["due"] is None
    assert "Check this date" in mod["items"][0]["note"]


@pytest.mark.parametrize(
    "reply, message",
    [
        (groq.APIConnectionError(request=REQUEST), "couldn&#39;t read that"),
        (ValueError("reply was cut off"), "couldn&#39;t read that"),
        (
            groq.RateLimitError(
                "slow down", response=httpx.Response(429, request=REQUEST), body=None
            ),
            "The AI is busy",
        ),
        ({"code": "", "title": "", "items": []}, "No graded items found"),
    ],
)
def test_when_the_ai_fails(pretend_ai, reply, message):
    pretend_ai(reply)
    page = upload()
    assert message in page
    assert "my outline text" in page  # What the student pasted isn't lost.
    assert "Show a saved example instead" in page


def test_saved_example_still_works_when_the_ai_fails(pretend_ai):
    pretend_ai(groq.APIConnectionError(request=REQUEST))
    page = upload(use_example="yes")
    assert "This is a saved example" in page
