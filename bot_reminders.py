"""Sends reminders at the right time."""

import time

from app import singapore_now
from bot_messages import reminder_message
from bot_storage import get_mods, get_people, mark_reminded, was_reminded


def send_reminders(bot, now):
    """Send today's reminders to everyone who hasn't had one yet."""
    if now.hour < 9:
        return  # Too early in the morning.

    today = now.date()
    for chat_id in get_people():
        if was_reminded(chat_id, today):
            continue
        text = reminder_message(get_mods(chat_id), today)
        if text is None:
            continue
        try:
            bot.send_message(chat_id, text)
            mark_reminded(chat_id, today)
        except Exception as error:
            # One person's problem shouldn't stop everyone else's reminder.
            print("Reminder failed:", type(error).__name__)


def keep_checking(bot):
    """Check for reminders every 10 minutes, forever."""
    while True:
        send_reminders(bot, singapore_now())
        time.sleep(600)