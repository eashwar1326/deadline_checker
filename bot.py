import os

import telebot
from dotenv import load_dotenv
from bot_messages import week_message

load_dotenv()
bot = telebot.TeleBot(os.environ["TELEGRAM_BOT_TOKEN"])


@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(message, "Hi! I keep track of your deadlines.")

@bot.message_handler(commands=["week"])
def week(message):
    words = message.text.split()
    allowed = [str(number) for number in range(1, 14)]

    if len(words) == 2 and words[1] in allowed:
        bot.reply_to(message, week_message(int(words[1])))
    else:
        bot.reply_to(message, "Send a week from 1 to 13, like this: /week 9")
        
print("Bot is running. Press Ctrl+C to stop.")
bot.infinity_polling()