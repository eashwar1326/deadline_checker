"""Writes the messages the bot sends."""

from app import find_next, group_deadlines, load_data, singapore_now

from datetime import timedelta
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

def reminder_message(codes, today):
    """Return a reminder for anything due in 1 or 7 days, or None."""
    weeks, undated, outside = group_deadlines(load_data(), codes)
    deadlines = list(outside)
    for week in weeks.values():
        deadlines += week["deadlines"]

    parts = []
    for deadline in deadlines:
        days = (deadline["due"].date() - today).days
        if days == 1:
            parts.append(f"Due tomorrow!\n{describe(deadline)}")
        elif days == 7:
            parts.append(f"Due in a week\n{describe(deadline)}")

    if not parts:
        return None
    return "⏰ Reminder\n\n" + "\n\n".join(parts)


def demo_message(codes):
    """Show the reminder for this person's next deadline right now."""
    weeks, undated, outside = group_deadlines(load_data(), codes)
    coming = find_next(weeks, outside, singapore_now())

    if not coming:
        return "No more dated deadlines!"

    day_before = coming[0]["due"].date() - timedelta(days=1)
    reminder = reminder_message(codes, day_before)
    return f"Demo: I'd send this on {day_before:%a %d %b}.\n\n{reminder}"