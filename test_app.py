"""Tests for the mod picker. Run them with: python -m pytest"""

import pytest

from app import app, find_busiest, group_deadlines, load_data, pick_colours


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


def test_each_week_shows_its_own_dates():
    weeks, undated, outside = group_deadlines(load_data(), [])
    assert str(weeks[1]["monday"]) == "2027-01-11"
    assert str(weeks["recess"]["monday"]) == "2027-03-01"
    assert str(weeks[8]["monday"]) == "2027-03-08"
    assert str(weeks[13]["sunday"]) == "2027-04-18"


def test_busiest_week():
    weeks, undated, outside = group_deadlines(load_data(), ["XX1002"])
    assert find_busiest(weeks) == 7
    weeks, undated, outside = group_deadlines(load_data(), [])
    assert find_busiest(weeks) is None


def test_extra_mods_share_a_colour():
    colours = pick_colours([{"code": f"M{number}"} for number in range(1, 11)])
    assert colours["M1"] == 1
    assert colours["M8"] == 8
    assert colours["M9"] == colours["M10"] == 0
