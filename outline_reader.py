"""Turns a pasted course outline into a mod with a list of deadlines.

FAKE FOR NOW: it ignores the text and returns a saved example.
The real AI call will replace the inside of read_outline later.
"""

import json
from pathlib import Path

EXAMPLE_FILE = Path(__file__).parent / "Sample" / "example_ai_result.json"


def read_outline(text):
    """Return (result, is_example).

    result has the same shape as one mod in answer_key.json.
    is_example is True when the result is the saved example, so the page
    can say so honestly.
    """
    with open(EXAMPLE_FILE, encoding="utf-8") as file:
        return json.load(file), True
