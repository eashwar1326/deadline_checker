"""Writes the messages the bot sends."""

from app import find_next, group_deadlines, load_data, singapore_now


def describe(deadline):
    """Return two lines about one deadline."""
    if deadline["weight"] is None:
        weight = "part of another item"
    else:
        weight = f"{deadline['weight']}%"
    when = deadline["due"].strftime("%a %d %b, %I:%M %p")
    return f"{deadline['code']} {deadline['name']} ({weight})\nDue {when}"


def week_message(week, codes):
    """Return a message listing everything due in a teaching week."""
    weeks, undated, outside = group_deadlines(load_data(), codes)
    info = weeks[week]

    if not info["deadlines"]:
        return f"Week {week}: nothing due!"

    parts = [f"Week {week}: {info['total']}% due"]
    for deadline in info["deadlines"]:
        parts.append(describe(deadline))
    return "\n\n".join(parts)


def next_message(codes):
    """Return a message with the next 3 deadlines."""
    weeks, undated, outside = group_deadlines(load_data(), codes)
    coming = find_next(weeks, outside, singapore_now())

    if not coming:
        return "No more dated deadlines!"

    parts = ["Next up:"]
    for deadline in coming:
        parts.append(f"{deadline['left']}\n{describe(deadline)}")
    return "\n\n".join(parts)