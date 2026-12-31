"""Works out which teaching week a date falls in."""


def get_teaching_week(due_date, week_1_monday, recess_monday):
    """Return the teaching week that due_date falls in.

    All three inputs are datetime.date objects.

    Returns:
        a whole number from 1 to 13  for a date in a teaching week
        the string "recess"          for a date in recess week
        None                         for a date before Week 1 or after Week 13
    """
    if due_date < week_1_monday:
        return None

    # // drops the remainder, so all 7 days of a week give the same number.
    # It starts from 0, so add 1 to make the first week Week 1.
    week = (due_date - week_1_monday).days // 7 + 1
    recess_week = (recess_monday - week_1_monday).days // 7 + 1

    if week == recess_week:
        return "recess"

    # Recess has no week number, so every week after it moves back by 1.
    if week > recess_week:
        week = week - 1

    if week > 13:
        return None

    return week
