"""Tests for adding a mod from its outline. Run with: python -m pytest"""

import pytest

from app import app
from outline_reader import read_outline
from review_form import build_mod, rows_from_result


@pytest.fixture
def browser():
    """A pretend browser that remembers cookies, new for every test."""
    return app.test_client()


def row(name="Quiz", weight="10", due="2027-02-05T23:59", note=""):
    return {"name": name, "weight": weight, "due": due, "note": note}


def form(rows, code="XX1004"):
    """The data a browser sends when the review form is submitted."""
    data = {"code": code, "title": "Sample Data Skills"}
    for field in ["name", "weight", "due", "note"]:
        data[field] = [r[field] for r in rows]
    return data


# --- Checking what the student typed ---


def test_empty_boxes_become_none_and_are_never_guessed():
    mod, errors = build_mod("xx1004", "", [row(weight="", due="")])
    assert errors == []
    assert mod["code"] == "XX1004"
    assert mod["items"][0]["weight"] is None
    assert mod["items"][0]["due"] is None


def test_row_with_no_name_is_removed():
    mod, errors = build_mod("XX1004", "", [row(), row(name="")])
    assert errors == []
    assert len(mod["items"]) == 1


@pytest.mark.parametrize("weight", ["abc", "-5", "101", "nan"])
def test_bad_weight_is_an_error(weight):
    mod, errors = build_mod("XX1004", "", [row(weight=weight)])
    assert len(errors) == 1


def test_bad_date_missing_code_and_no_items_are_errors():
    assert build_mod("XX1004", "", [row(due="tomorrow")])[1]
    assert build_mod(" ", "", [row()])[1]
    assert build_mod("XX1004", "", [])[1]


# --- Using the pages ---


def test_review_page_says_it_is_a_saved_example(browser):
    page = browser.post("/upload", data={"outline": "anything"}).text
    assert "This is a saved example" in page
    assert "Mini Project" in page


def test_empty_or_huge_outline_is_refused(browser):
    assert "Paste your outline first" in browser.post("/upload", data={"outline": " "}).text
    assert "too long" in browser.post("/upload", data={"outline": "x" * 20001}).text


def test_added_mod_shows_on_the_deadlines_page(browser):
    result, is_example = read_outline("anything")
    page = browser.post(
        "/add", data=form(rows_from_result(result)), follow_redirects=True
    ).text
    assert "Wed 24 Mar 2027, 02:30 PM" in page
    assert page.count("No exact date\n") == 1  # Only the final exam.


def test_other_visitors_do_not_see_my_mod(browser):
    browser.post("/add", data=form([row()]))
    assert "XX1004" in browser.get("/").text
    assert "XX1004" not in app.test_client().get("/").text


def test_my_version_replaces_the_sample_mod(browser):
    page = browser.post(
        "/add", data=form([row(name="My Quiz")], code="XX1001"), follow_redirects=True
    ).text
    assert "My Quiz" in page
    assert "Assignment 1" not in page


def test_mistakes_keep_what_was_typed_and_save_nothing(browser):
    page = browser.post("/add", data=form([row(name="My Quiz", weight="abc")])).text
    assert "My Quiz: weight must be" in page
    assert 'value="abc"' in page
    assert "XX1004" not in browser.get("/").text


def test_too_much_data_is_refused_not_lost(browser):
    # Different text in every row, so it can't be squeezed smaller.
    rows = [row(name=f"{i * 7919 ** 9:x}"[:80], note=f"{i * 104729 ** 12:x}") for i in range(1, 90)]
    assert "no space left" in browser.post("/add", data=form(rows)).text.replace("&#39;", "'")


def test_remove_added_mods(browser):
    browser.post("/add", data=form([row()]))
    browser.post("/clear")
    assert "XX1004" not in browser.get("/").text


def test_pasted_code_is_shown_as_text_not_run(browser):
    page = browser.post(
        "/add", data=form([row(name="<script>x</script>")]), follow_redirects=True
    ).text
    assert "<script>" not in page
