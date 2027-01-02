"""Tests for the bot's memory. Run with: python -m pytest test_bot_storage.py"""

import pytest

import bot_storage


@pytest.fixture(autouse=True)
def empty_database(tmp_path, monkeypatch):
    """Use a new, empty database for every test, never the real one."""
    monkeypatch.setattr(bot_storage, "DATABASE", tmp_path / "test.db")


def test_new_person_has_no_mods():
    assert bot_storage.get_mods(1111) == []


def test_tapping_a_mod_adds_it():
    bot_storage.toggle_mod(1111, "XX1003")
    bot_storage.toggle_mod(1111, "XX1001")
    assert bot_storage.get_mods(1111) == ["XX1001", "XX1003"]


def test_tapping_again_removes_it():
    bot_storage.toggle_mod(1111, "XX1001")
    bot_storage.toggle_mod(1111, "XX1001")
    assert bot_storage.get_mods(1111) == []


def test_people_do_not_share_mods():
    bot_storage.toggle_mod(1111, "XX1001")
    bot_storage.toggle_mod(2222, "XX1002")
    assert bot_storage.get_mods(1111) == ["XX1001"]
    assert bot_storage.get_mods(2222) == ["XX1002"]
