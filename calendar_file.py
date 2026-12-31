"""Makes a calendar file that Google, Apple and Outlook calendars can read."""

from datetime import datetime, timedelta, timezone

from icalendar import Alarm, Calendar, Event

# Singapore is always 8 hours ahead of UTC.
SINGAPORE = timezone(timedelta(hours=8))


def make_calendar(mods):
    """Return the text of a calendar file with every dated item."""
    calendar = Calendar()
    calendar.add("prodid", "-//Semester deadlines//EN")
    calendar.add("version", "2.0")

    for mod in mods:
        for number, item in enumerate(mod["items"]):
            if item["due"] is None:
                continue  # Never make up a date.

            title = f"{mod['code']} {item['name']}"
            if item["weight"] is not None:
                title += f" ({item['weight']}%)"
            due = datetime.fromisoformat(item["due"]).replace(tzinfo=SINGAPORE)

            event = Event()
            # The same item always gets the same ID, so a calendar app can
            # update it instead of adding it twice.
            event.add("uid", f"{mod['code']}-{number}@semester-deadlines")
            event.add("dtstamp", datetime.now(timezone.utc))
            event.add("dtstart", due.astimezone(timezone.utc))
            event.add("summary", title)
            if item.get("note"):
                event.add("description", item["note"])

            reminder = Alarm()
            reminder.add("action", "DISPLAY")
            reminder.add("description", title)
            reminder.add("trigger", timedelta(days=-1))
            event.add_component(reminder)
            calendar.add_component(event)

    return calendar.to_ical()
