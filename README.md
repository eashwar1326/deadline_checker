# Semester deadlines

See every graded deadline for your NTU mods, week by week, with how much each one is worth.

> **All mods and dates here are made-up sample data.** This is a student hackathon project and isn't an official NTU site.

![The deadlines page with three mods picked. A chart shows Week 9 is the busiest week.](screenshots/deadlines.jpg)

## The problem

Every mod has its own outline, written in its own way. One gives exact dates, another only says "Sunday of Week 7", and a later announcement can change both. It's hard to see that several big deadlines fall in the same week until it's too late.

In our sample data, **Week 9 has a deadline from all three mods**: an essay worth 40% of one, a quiz worth 10% of another and an exercise worth 2% of the third. You wouldn't notice that from any single outline.

## What it does

- **Pick your mods** and see only their deadlines. Your choices are in the page address, so you can bookmark them.
- **See what's next**, with how many days are left.
- **Add every dated deadline to your calendar** with one downloaded file.
- **Spot busy weeks at a glance** with a chart of the whole semester, coloured by mod.
- **See each teaching week**, from Week 1 to 13 with recess in between, and the total weight due.
- **Never guesses a date.** Anything without an exact date goes in its own "No exact date yet" section.
- **Add a mod from its outline.** Paste the text and AI finds the deadlines, even from wording like "Sunday of Week 3". You check them and fix any mistakes before they are added, and it warns you if the weights don't add up to 100%.

**In Telegram**, the bot answers quick questions and messages you first:

| Command | What it does |
|---|---|
| `/mods` | Pick your mods with buttons |
| `/week 9` | See what's due in a week |
| `/next` | See your next 3 deadlines |
| `/demo` | See what a reminder looks like |

It reminds you 7 days and 1 day before each deadline. For now it uses the sample mods, not ones you add on the website.

![The review page, where each deadline can be corrected before it is added.](screenshots/review.jpg)

## What works today

| Feature | Status |
|---|---|
| Deadlines by week, with totals | Working |
| Mod picker | Working |
| Next deadlines and calendar file | Working |
| AI that reads a pasted outline, with a review page | Working, needs a Groq API key |
| Telegram bot with reminders | Working |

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

### Turn on the AI

Without a key, the outline page shows a clearly labelled saved example. To use the real AI, create a free key at [console.groq.com/keys](https://console.groq.com/keys), then make a file called `.env` next to `app.py` with this line:

```
GROQ_API_KEY=your_key_here
```

Never commit this file. Git already ignores it. Text you paste is sent to Groq, so don't paste anything private.

### Run the Telegram bot

Make a bot with [@BotFather](https://t.me/BotFather), then add its token to `.env`:

```
TELEGRAM_BOT_TOKEN=your_token_here
```

Then run:

```powershell
.\.venv\Scripts\python.exe bot.py
```

### Run the tests

To run the tests, use the same Python with `-m pytest`. On Windows:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## How it works

1. `app.py` reads the mods and the semester calendar from `Sample/answer_key.json`.
2. `weeks.py` turns each due date into a teaching week. Recess has no week number, so it is handled separately.
3. `app.py` groups the deadlines by week and adds up the weights.
4. The page is filled in from `templates/index.html`. The chart is plain HTML and CSS, with no JavaScript.

For a pasted outline, `outline_reader.py` sends the text and the semester calendar to an AI model on Groq. The AI must reply in a fixed format and leave a date empty when the outline doesn't give one. Nothing is added until you have checked it.

`bot.py` uses the same code to group deadlines and work out weeks, and keeps each person's mods in a small SQLite database. Online, `web.py` runs the website and bot together: Telegram sends each message to the website, and a GitHub Actions timer starts the reminders each morning.

### How accurate is the AI?

`check_ai.py` compares the AI's answers with the correct ones. On 1 January 2027 it got **all 26 items right** across our 4 sample outlines, including week-only dates and a deadline changed by a later announcement. That is a small test on made-up outlines, so real ones may be harder. This is why the review page exists.

### Files

| File | What it does |
|---|---|
| `app.py` | The Flask app and its pages |
| `weeks.py` | Works out the teaching week for a date |
| `outline_reader.py` | Turns an outline into deadlines using AI |
| `calendar_file.py` | Makes the calendar file |
| `bot.py`, `bot_messages.py`, `bot_storage.py`, `bot_reminders.py` | The Telegram bot |
| `web.py`, `connect_bot.py` | Run the website and bot together online |
| `review_form.py` | Checks what is typed on the review page |
| `templates/`, `static/` | The pages and their styling |
| `Sample/` | Made-up outlines and data |
| `check_ai.py` | Measures how accurate the AI is |
| `test_*.py`, `conftest.py` | Tests, which never use the real AI or bot |

Mods you add on the website are kept in a cookie in your own browser. The bot stores only your Telegram chat ID, the mods you picked and the days it reminded you. There is no login.

## Built with

Python, Flask, pytest and Groq (running `gpt-oss-120b`), with coding help from [Claude Code](https://claude.com/claude-code).
