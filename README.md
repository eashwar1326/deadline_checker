# Semester deadlines

See every graded deadline for your NTU mods, week by week, with how much each one is worth.

> **All mods and dates here are made-up sample data.** This is a student hackathon project and isn't an official NTU site.

![The deadlines page with three mods picked. Week 9 has three deadlines worth 52% in total.](screenshots/deadlines.jpg)

## The problem

Every mod has its own outline, written in its own way. One gives exact dates, another only says "Sunday of Week 7", and a later announcement can change both. It's hard to see that several big deadlines fall in the same week until it's too late.

In our sample data, **Week 9 has a deadline from all three mods**: an essay worth 40% of one, a quiz worth 10% of another and an exercise worth 2% of the third. You wouldn't notice that from any single outline.

## What it does

- **Pick your mods** and see only their deadlines. Your choices are in the page address, so you can bookmark them.
- **See each teaching week**, from Week 1 to 13 with recess in between, and the total weight due.
- **Never guesses a date.** Anything without an exact date goes in its own "No exact date yet" section.
- **Add a mod from its outline.** Paste the text, check the deadlines found, fix any mistakes, then add it.

![The review page, where each deadline can be corrected before it is added.](screenshots/review.jpg)

## What works today

| Feature | Status |
|---|---|
| Deadlines by week, with totals | Working |
| Mod picker | Working |
| Paste an outline, then review and add it | Working, but **it always returns a saved example** |
| AI that reads the outline | Not connected yet |
| Telegram bot | Planned |

## Run it on your computer

You need [Python 3](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads).

**Windows (PowerShell)**

```powershell
git clone https://github.com/eashwar1326/deadline_checker.git
cd deadline_checker
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

**Mac or Linux**

```bash
git clone https://github.com/eashwar1326/deadline_checker.git
cd deadline_checker
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

Then open http://127.0.0.1:5000.

To try adding a mod, click **Add a mod from its outline** and paste the text from [`Sample/XX1004_outline_example.txt`](Sample/XX1004_outline_example.txt).

To run the tests, use the same Python with `-m pytest`. On Windows:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## How it works

1. `app.py` reads the mods and the semester calendar from `Sample/answer_key.json`.
2. `weeks.py` turns each due date into a teaching week. Recess has no week number, so it is handled separately.
3. `app.py` groups the deadlines by week and adds up the weights.
4. The page is filled in from `templates/index.html`.

| File | What it does |
|---|---|
| `app.py` | The Flask app and its pages |
| `weeks.py` | Works out the teaching week for a date |
| `outline_reader.py` | Turns an outline into deadlines (a saved example for now) |
| `review_form.py` | Checks what is typed on the review page |
| `templates/`, `static/` | The pages and their styling |
| `Sample/` | Made-up outlines and data |
| `test_*.py` | Tests |

Mods you add are kept in a cookie in your own browser. There is no database or login.

## Built with

Python, Flask and pytest, with coding help from [Claude Code](https://claude.com/claude-code).
