"""Settings pytest uses for every test."""

import pytest


@pytest.fixture(autouse=True)
def no_real_ai(monkeypatch):
    """Hide the real key, so tests never use up our free AI requests."""
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
