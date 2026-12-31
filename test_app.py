"""Tests for the mod picker. Run them with: python -m pytest"""

import pytest

from app import app, group_deadlines, load_data


# Each row: the mods picked, then the totals we worked out by hand.
@pytest.mark.parametrize(
    "chosen, week_7, week_9, undated_count",
    [
        ([], 0, 0, 0),
        (["XX1001"], 0, 10, 1),
        (["XX1002"], 27, 2, 2),
        (["XX1003"], 0, 40, 2),
        (["XX1001", "XX1002"], 27, 12, 3),
        (["XX1001", "XX1003"], 0, 50, 3),
        (["XX1002", "XX1003"], 27, 42, 4),
        (["XX1001", "XX1002", "XX1003"], 27, 52, 5),
    ],
)
def test_totals_for_every_combination(chosen, week_7, week_9, undated_count):
    weeks, undated, outside = group_deadlines(load_data(), chosen)
    assert weeks[7]["total"] == week_7
    assert weeks[9]["total"] == week_9
    assert len(undated) == undated_count
    assert outside == []


def get_page(address):
    """Open a page without starting the website, and return its HTML."""
    return app.test_client().get(address).get_data(as_text=True)


def test_page_only_shows_ticked_mods():
    page = get_page("/?mods=XX1001&mods=XX1003")
    assert "Assignment 1" in page  # XX1001
    assert "Individual Essay" in page  # XX1003
    assert "Midterm" not in page  # XX1002


def test_page_asks_for_a_mod_when_none_are_ticked():
    page = get_page("/")
    assert "Tick at least one mod" in page
    assert "Week 1" not in page


def test_unknown_mod_is_ignored():
    assert "Tick at least one mod" in get_page("/?mods=ABC123")
