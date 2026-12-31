"""Flask app that shows every graded deadline, week by week."""

import json
from datetime import date, datetime
from pathlib import Path

from flask import Flask, render_template

from weeks import get_teaching_week

DATA_FILE = Path(__file__).parent / "Sample" / "answer_key.json"

# The order the weeks appear on the page.
WEEK_ORDER = [1, 2, 3, 4, 5, 6, 7, "recess", 8, 9, 10, 11, 12, 13]

app = Flask(__name__)


def load_data():
    """Read the JSON file and return it as a Python dictionary."""
    with open(DATA_FILE, encoding="utf-8") as file:
        return json.load(file)


def group_deadlines(data):
    """Sort every item into its week, "undated" or "outside"."""
    week_1_monday = date.fromisoformat(data["calendar"]["week_1_monday"])
    recess_monday = date.fromisoformat(data["calendar"]["recess_monday"])

    # Start with every week empty, so empty weeks still show on the page.
    weeks = {}
    for week in WEEK_ORDER:
        weeks[week] = {"deadlines": [], "total": 0}
    undated = []
    outside = []

    for mod in data["mods"]:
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
    """Build the home page."""
    weeks, undated, outside = group_deadlines(load_data())
    return render_template(
        "index.html", weeks=weeks, undated=undated, outside=outside
    )


if __name__ == "__main__":
    app.run(debug=True)
