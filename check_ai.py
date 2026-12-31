"""Measures how well the real AI reads our sample outlines.

This uses 4 of your free AI requests, so it isn't part of the tests.
Run it with: python check_ai.py
"""

import json
import time
from pathlib import Path

from app import load_data
from outline_reader import OutlineError, load_example, read_outline

SAMPLE = Path(__file__).parent / "Sample"

# Which files to paste for each mod.
OUTLINES = {
    "XX1001": ["XX1001_outline_clean.txt"],
    "XX1002": ["XX1002_outline_weeks_only.txt"],
    "XX1003": ["XX1003_outline_date_changes.txt", "XX1003_announcement.txt"],
    "XX1004": ["XX1004_outline_example.txt"],
}


def find_match(item, found):
    """Find the AI's version of an item by name, ignoring capital letters."""
    for other in found:
        if other["name"].strip().lower() == item["name"].lower():
            return other
    return None


def compare(expected, found):
    """Print what differs, and return how many items were right."""
    right = 0
    found = list(found)
    for item in expected:
        match = find_match(item, found)
        if match is None:
            print(f"  MISSING  {item['name']} ({item['weight']}%, {item['due']})")
            continue
        found.remove(match)
        if match["due"] == item["due"] and match["weight"] == item["weight"]:
            right += 1
        else:
            print(f"  WRONG    {item['name']}")
            print(f"           should be {item['weight']}%, {item['due']}")
            print(f"           AI said   {match['weight']}%, {match['due']}")
    for extra in found:
        print(f"  EXTRA    {extra['name']} ({extra['weight']}%, {extra['due']})")
    return right


def main():
    data = load_data()
    answers = {mod["code"]: mod["items"] for mod in data["mods"]}
    answers["XX1004"] = load_example()["items"]

    total = 0
    total_right = 0
    for number, (code, files) in enumerate(OUTLINES.items()):
        if number > 0:
            time.sleep(15)  # Stay under Groq's limit per minute.

        text = "\n\n".join((SAMPLE / name).read_text(encoding="utf-8") for name in files)
        total += len(answers[code])
        try:
            mod, is_example = read_outline(text, data["calendar"])
        except OutlineError as problem:
            print(f"{code}: failed. {problem}")
            continue
        if is_example:
            print("No GROQ_API_KEY found in .env, so there is no AI to check.")
            return

        print(f"{code}: {json.dumps(mod['title'])}")
        right = compare(answers[code], mod["items"])
        total_right += right
        print(f"  {right} of {len(answers[code])} items right")

    print(f"Total: {total_right} of {total} items right")


if __name__ == "__main__":
    main()
