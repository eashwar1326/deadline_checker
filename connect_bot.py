"""Connects Telegram to the online website. Run it once, on the server:

    python connect_bot.py https://yourusername.pythonanywhere.com

To use bot.py on your own computer again, disconnect it first:

    python connect_bot.py off
"""

import os
import sys

from bot import COMMANDS, bot


def main():
    if len(sys.argv) != 2:
        print(__doc__)
    elif sys.argv[1] == "off":
        bot.remove_webhook()
        print("Disconnected. You can run bot.py on your computer now.")
    elif sys.argv[1].startswith("https://"):
        address = sys.argv[1].rstrip("/") + "/telegram"
        bot.set_my_commands(COMMANDS)
        bot.set_webhook(url=address, secret_token=os.environ["BOT_SECRET"])
        print("Connected. Telegram now sends messages to", address)
    else:
        print("The address must start with https://")


if __name__ == "__main__":
    main()
