import os
import threading

import telebot
from dotenv import load_dotenv
from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

from app import load_data
from bot_messages import next_message, week_message, demo_message
from bot_storage import get_mods, toggle_mod
from bot_reminders import keep_checking

load_dotenv()
# Handle one message at a time, because the online version has no extra threads.
bot = telebot.TeleBot(os.environ["TELEGRAM_BOT_TOKEN"], threaded=False)

# The commands people see when they type /
COMMANDS = [
    telebot.types.BotCommand("mods", "Pick your mods"),
    telebot.types.BotCommand("week", "See what's due, like /week 9"),
    telebot.types.BotCommand("next", "See your next 3 deadlines"),
    telebot.types.BotCommand("demo", "See what a reminder looks like"),
]


@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(message, "Hi! I keep track of your deadlines. Pick your mods with /mods, then try /week 9")


def mod_buttons(chat_id):
    """Make one button per mod, with a tick on the ones this person picked."""
    picked = get_mods(chat_id)
    buttons = InlineKeyboardMarkup()
    for mod in load_data()["mods"]:
        tick = "✅ " if mod["code"] in picked else ""
        label = f"{tick}{mod['code']} {mod['title']}"
        buttons.add(InlineKeyboardButton(label, callback_data=mod["code"]))
    return buttons


@bot.message_handler(commands=["mods"])
def mods(message):
    chat_id = message.chat.id
    bot.send_message(chat_id, "Tap your mods:", reply_markup=mod_buttons(chat_id))


@bot.callback_query_handler(func=lambda call: True)
def mod_tapped(call):
    chat_id = call.message.chat.id
    toggle_mod(chat_id, call.data)
    bot.edit_message_reply_markup(
        chat_id, call.message.message_id, reply_markup=mod_buttons(chat_id)
    )
    bot.answer_callback_query(call.id)


@bot.message_handler(commands=["week"])
def week(message):
    words = message.text.split()
    allowed = [str(number) for number in range(1, 14)]
    codes = get_mods(message.chat.id)

    if not codes:
        bot.reply_to(message, "Pick your mods first: /mods")
    elif len(words) == 2 and words[1] in allowed:
        bot.reply_to(message, week_message(int(words[1]), codes))
    else:
        bot.reply_to(message, "Send a week from 1 to 13, like this: /week 9")

@bot.message_handler(commands=["next"])
def next_up(message):
    codes = get_mods(message.chat.id)

    if codes:
        bot.reply_to(message, next_message(codes))
    else:
        bot.reply_to(message, "Pick your mods first: /mods")

@bot.message_handler(commands=["demo"])
def demo(message):
    codes = get_mods(message.chat.id)

    if codes:
        bot.reply_to(message, demo_message(codes))
    else:
        bot.reply_to(message, "Pick your mods first: /mods")


# This part only runs for "python bot.py", not when web.py uses this file.
if __name__ == "__main__":
    bot.set_my_commands(COMMANDS)
    threading.Thread(target=keep_checking, args=(bot,), daemon=True).start()
    print("Bot is running. Press Ctrl+C to stop.")
    bot.infinity_polling()
