"""Settings pytest uses for every test."""

import os

import pytest

# Pretend keys, set before anything loads .env, so tests can't use the real bot.
os.environ["TELEGRAM_BOT_TOKEN"] = "123456:pretend-token"
os.environ["BOT_SECRET"] = "test-secret"


@pytest.fixture(autouse=True)
def no_real_ai(monkeypatch):
    """Hide the real key, so tests never use up our free AI requests."""
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
