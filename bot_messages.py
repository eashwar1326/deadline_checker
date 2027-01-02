"""Writes the messages the bot sends."""

from app import group_deadlines, load_data


def week_message(week):
    """Return a message listing everything due in a teaching week."""
    data = load_data()
    codes = [mod["code"] for mod in data["mods"]]
    weeks, undated, outside = group_deadlines(data, codes)
    info = weeks[week]

    if not info["deadlines"]:
        return f"Week {week}: nothing due!"

    lines = [f"Week {week}: {info['total']}% due"]
    for deadline in info["deadlines"]:
        when = deadline["due"].strftime("%a %d %b, %I:%M %p")
        if deadline["weight"] is None:
            weight = "part of another item"
        else:
            weight = f"{deadline['weight']}%"
        lines.append("")
        lines.append(f"{deadline['code']} {deadline['name']} ({weight})")
        lines.append(f"Due {when}")
    return "\n".join(lines)