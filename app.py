"""Flask app that shows every graded deadline, week by week."""

import json
import os
from datetime import date, datetime, timedelta
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, session, url_for

from calendar_file import SINGAPORE, make_calendar
from outline_reader import OutlineError, load_example, read_outline
from review_form import build_mod, rows_from_form, rows_from_result, total_weight
from weeks import get_teaching_week

# Read secret keys from the .env file, if there is one.
load_dotenv(Path(__file__).parent / ".env")

DATA_FILE = Path(__file__).parent / "Sample" / "answer_key.json"

# The order the weeks appear on the page.
WEEK_ORDER = [1, 2, 3, 4, 5, 6, 7, "recess", 8, 9, 10, 11, 12, 13]

# The longest outline we accept, in characters. Groq's free plan limits how
# much text we can send each minute.
MAX_OUTLINE = 10000

# Browsers only keep about 4000 characters per cookie, so stay below that.
MAX_COOKIE = 3800

BLANK_ROW = {"name": "", "weight": "", "due": "", "note": ""}

app = Flask(__name__)

# Flask signs the session cookie with this key so nobody can edit it.
# The real website must set its own SECRET_KEY.
app.secret_key = os.environ.get("SECRET_KEY", "only-for-my-own-computer")
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


def load_data():
    """Read the JSON file and return it as a Python dictionary."""
    with open(DATA_FILE, encoding="utf-8") as file:
        return json.load(file)


def all_mods(data):
    """Return the sample mods plus the ones this visitor added."""
    added = session.get("added", {})
    mods = {mod["code"]: mod for mod in data["mods"]}
    # If a visitor adds a mod we already have, this uses their version.
    mods.update(added)
    return list(mods.values())


def find_chosen(mods):
    """Return the codes of the ticked mods.

    /?mods=XX1001&mods=XX1003 gives ["XX1001", "XX1003"].
    """
    ticked = request.args.getlist("mods")
    # Only keep codes that are really in our data.
    return [mod["code"] for mod in mods if mod["code"] in ticked]


def pick_colours(mods):
    """Give each mod a colour number from 1 to 8. Any extra mods share 0."""
    colours = {}
    for number, mod in enumerate(mods, start=1):
        colours[mod["code"]] = number if number <= 8 else 0
    return colours


def find_busiest(weeks):
    """Return the week with the most weight due, or None if there is none."""
    busiest = max(weeks, key=lambda week: weeks[week]["total"])
    return busiest if weeks[busiest]["total"] > 0 else None


def fits_in_cookie(added):
    """Check that the added mods are small enough for the browser to keep."""
    serializer = app.session_interface.get_signing_serializer(app)
    return len(serializer.dumps({"added": added})) <= MAX_COOKIE


def singapore_now():
    """Return the time in Singapore, even if the server is elsewhere."""
    return datetime.now(SINGAPORE).replace(tzinfo=None)


def find_next(weeks, outside, now):
    """Return the next 3 deadlines, each with how long is left."""
    deadlines = list(outside)
    for week in weeks.values():
        deadlines += week["deadlines"]

    coming = [deadline for deadline in deadlines if deadline["due"] >= now]
    coming.sort(key=lambda deadline: deadline["due"])

    for deadline in coming[:3]:
        days = (deadline["due"].date() - now.date()).days
        if days == 0:
            deadline["left"] = "Today"
        elif days == 1:
            deadline["left"] = "Tomorrow"
        else:
            deadline["left"] = f"In {days} days"
    return coming[:3]


def group_deadlines(data, chosen):
    """Sort the chosen mods' items into weeks, "undated" or "outside".

    chosen is a list of mod codes, such as ["XX1001", "XX1003"].
    """
    week_1_monday = date.fromisoformat(data["calendar"]["week_1_monday"])
    recess_monday = date.fromisoformat(data["calendar"]["recess_monday"])

    # Start with every week empty, so empty weeks still show on the page.
    weeks = {}
    for number, week in enumerate(WEEK_ORDER):
        monday = week_1_monday + timedelta(weeks=number)
        weeks[week] = {
            "monday": monday,
            "sunday": monday + timedelta(days=6),
            "deadlines": [],
            "total": 0,
        }
    undated = []
    outside = []

    for mod in data["mods"]:
        if mod["code"] not in chosen:
            continue

        for item in mod["items"]:
            deadline = {
                "code": mod["code"],
                "name": item["name"],
                "weight": item["weight"],
                "note": item.get("note"),  # None if the item has no note
                "due": None,
            }

            if item["due"] is None:
                undated.append(deadline)
                continue

            deadline["due"] = datetime.fromisoformat(item["due"])
            week = get_teaching_week(
                deadline["due"].date(), week_1_monday, recess_monday
            )

            if week is None:
                outside.append(deadline)
                continue

            weeks[week]["deadlines"].append(deadline)
            if deadline["weight"] is not None:
                weeks[week]["total"] += deadline["weight"]

    # Earliest deadline first within each week.
    for week in weeks.values():
        week["deadlines"].sort(key=lambda deadline: deadline["due"])

    return weeks, undated, outside


@app.route("/")
def index():
    """Build the home page for the mods ticked by the student."""
    data = load_data()
    data["mods"] = all_mods(data)

    chosen = find_chosen(data["mods"])
    weeks, undated, outside = group_deadlines(data, chosen)

    now = singapore_now()
    this_week = get_teaching_week(
        now.date(),
        date.fromisoformat(data["calendar"]["week_1_monday"]),
        date.fromisoformat(data["calendar"]["recess_monday"]),
    )
    return render_template(
        "index.html",
        mods=data["mods"],
        chosen=chosen,
        colours=pick_colours(data["mods"]),
        busiest=find_busiest(weeks),
        next_up=find_next(weeks, outside, now),
        this_week=this_week,
        weeks=weeks,
        undated=undated,
        outside=outside,
        has_added=bool(session.get("added")),
    )


@app.route("/calendar.ics")
def calendar_download():
    """Download the ticked mods' deadlines as a calendar file."""
    mods = all_mods(load_data())
    chosen = find_chosen(mods)
    text = make_calendar([mod for mod in mods if mod["code"] in chosen])
    headers = {
        "Content-Type": "text/calendar; charset=utf-8",
        "Content-Disposition": "attachment; filename=deadlines.ics",
    }
    return text, 200, headers


@app.route("/upload", methods=["GET", "POST"])
def upload():
    """Show the paste page, then the review page once text is sent."""
    if request.method == "GET":
        return render_template("upload.html", max_length=MAX_OUTLINE)

    outline = request.form.get("outline", "").strip()
    error = None
    if not outline:
        error = "Paste your outline first."
    elif len(outline) > MAX_OUTLINE:
        error = "That outline is too long. Paste only the assessment part."
    if error:
        return render_template(
            "upload.html", error=error, outline=outline, max_length=MAX_OUTLINE
        )

    if "use_example" in request.form:
        result, is_example = load_example(), True
    else:
        try:
            result, is_example = read_outline(outline, load_data()["calendar"])
        except OutlineError as problem:
            return render_template(
                "upload.html",
                error=str(problem),
                outline=outline,
                max_length=MAX_OUTLINE,
                offer_example=True,
            )

    rows = rows_from_result(result)
    return render_template(
        "review.html",
        code=result["code"],
        title=result["title"],
        rows=rows + [BLANK_ROW],
        total=total_weight(rows),
        is_example=is_example,
    )


@app.route("/add", methods=["POST"])
def add_mod():
    """Save the checked mod in the visitor's browser, or show what's wrong."""
    code = request.form.get("code", "")
    title = request.form.get("title", "")
    rows = rows_from_form(request.form)
    mod, errors = build_mod(code, title, rows)

    added = dict(session.get("added", {}))
    added[mod["code"]] = mod
    if not errors and not fits_in_cookie(added):
        errors.append("There's no space left. Remove your added mods first.")

    if errors:
        return render_template(
            "review.html",
            code=code,
            title=title,
            rows=rows,
            total=total_weight(rows),
            errors=errors,
            is_example="is_example" in request.form,
        )

    session["added"] = added
    return redirect(url_for("index", mods=mod["code"]))


@app.route("/clear", methods=["POST"])
def clear_added():
    """Forget every mod this visitor added."""
    session.pop("added", None)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
