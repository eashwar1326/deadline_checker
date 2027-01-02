"""Runs the website and the bot together when they are online.

On your own computer, use app.py for the website and bot.py for the bot.
Online, Telegram sends each message to our website instead (a "webhook"),
so nothing has to run non-stop.
"""

import hmac
import logging
import os

from flask import abort, request
from telebot.types import Update

from app import app, singapore_now
from bot import bot
from bot_reminders import send_reminders

# Only Telegram and our reminder timer know this password.
BOT_SECRET = os.environ["BOT_SECRET"]


def check_secret(header):
    """Refuse the request unless it includes our password."""
    given = request.headers.get(header, "")
    if not hmac.compare_digest(given.encode(), BOT_SECRET.encode()):
        abort(403)


@app.route("/telegram", methods=["POST"])
def telegram_message():
    """Telegram calls this when someone messages the bot or taps a button."""
    check_secret("X-Telegram-Bot-Api-Secret-Token")
    try:
        bot.process_new_updates([Update.de_json(request.get_data(as_text=True))])
    except Exception as error:
        # If we don't say "ok", Telegram sends the same message again and again.
        logging.error("Bot failed: %s", type(error).__name__)
    return "ok"


@app.route("/remind", methods=["POST"])
def remind():
    """Our timer calls this every morning to send the reminders."""
    check_secret("X-Reminder-Secret")
    send_reminders(bot, singapore_now())
    return "ok"
