"""Helpers for the page where a student checks deadlines before adding them.

A "row" is one line of the form. Everything in it is text, because that is
what a web form sends us.
"""

from datetime import datetime

FIELDS = ["name", "weight", "due", "note"]


def rows_from_result(result):
    """Turn the outline reader's items into rows for the form."""
    rows = []
    for item in result["items"]:
        row = {}
        for field in FIELDS:
            value = item.get(field)
            row[field] = "" if value is None else str(value)
        rows.append(row)
    return rows


def rows_from_form(form):
    """Collect the rows the student sent back."""
    columns = [form.getlist(field) for field in FIELDS]
    return [dict(zip(FIELDS, values)) for values in zip(*columns)]


def total_weight(rows):
    """Add up the weights, skipping empty boxes and anything not a number."""
    total = 0
    for row in rows:
        try:
            total += float(row["weight"])
        except ValueError:
            continue
    return round(total, 2)


def build_mod(code, title, rows):
    """Check what the student typed. Return (mod, errors)."""
    code = code.strip().upper()
    errors = []
    items = []

    if not code:
        errors.append("Fill in the mod code.")

    for row in rows:
        name = row["name"].strip()
        if not name:
            continue  # A row with no name is one the student removed.

        # An empty box means "unknown", so we store None and never guess.
        weight = None
        if row["weight"].strip():
            try:
                weight = float(row["weight"])
            except ValueError:
                weight = -1  # Not a number, so fail the check below.
            if not 0 <= weight <= 100:
                errors.append(f"{name}: weight must be a number from 0 to 100.")
            elif weight == int(weight):
                weight = int(weight)  # Show 10%, not 10.0%.

        due = None
        if row["due"].strip():
            try:
                due = datetime.fromisoformat(row["due"]).strftime("%Y-%m-%dT%H:%M")
            except ValueError:
                errors.append(f"{name}: the due date isn't valid.")

        items.append(
            {
                "name": name,
                "weight": weight,
                "due": due,
                "note": row["note"].strip() or None,
            }
        )

    if not items:
        errors.append("Keep at least one item.")

    return {"code": code, "title": title.strip(), "items": items}, errors
