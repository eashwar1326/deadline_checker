"""Remembers which mods each person picked."""

import sqlite3
from pathlib import Path

DATABASE = Path(__file__).parent / "bot.db"


def connect():
    """Open the database, and make the table the first time."""
    db = sqlite3.connect(DATABASE)
    db.execute(
        "CREATE TABLE IF NOT EXISTS picks "
        "(chat_id INTEGER, code TEXT, PRIMARY KEY (chat_id, code))"
    )
    return db


def get_mods(chat_id):
    """Return the mod codes this person picked."""
    db = connect()
    rows = db.execute(
        "SELECT code FROM picks WHERE chat_id = ? ORDER BY code", (chat_id,)
    ).fetchall()
    db.close()
    return [row[0] for row in rows]


def toggle_mod(chat_id, code):
    """Add the mod if it isn't picked, or remove it if it is."""
    picked = code in get_mods(chat_id)
    db = connect()
    if picked:
        db.execute("DELETE FROM picks WHERE chat_id = ? AND code = ?", (chat_id, code))
    else:
        db.execute("INSERT INTO picks VALUES (?, ?)", (chat_id, code))
    db.commit()
    db.close()