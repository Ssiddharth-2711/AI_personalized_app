
from datetime import date, datetime, timedelta


def calculate_streak(completion_timestamps):
    """
    Calculate the current and longest study streak.

    completion_timestamps: list of completed_at datetime values.
    A study day counts when at least one task was completed.
    """

    study_dates = set()

    for timestamp in completion_timestamps:
        if timestamp is None:
            continue

        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(
                timestamp.replace("Z", "+00:00")
            )

        study_dates.add(timestamp.date())

    if not study_dates:
        return {
            "current_streak": 0,
            "longest_streak": 0,
            "study_days": 0,
        }

    sorted_dates = sorted(study_dates)

    longest_streak = 1
    running_streak = 1

    for index in range(1, len(sorted_dates)):
        difference = (
            sorted_dates[index] - sorted_dates[index - 1]
        ).days

        if difference == 1:
            running_streak += 1
        else:
            running_streak = 1

        longest_streak = max(
            longest_streak,
            running_streak,
        )

    today = date.today()
    yesterday = today - timedelta(days=1)

    latest_date = max(study_dates)

    if latest_date not in (today, yesterday):
        current_streak = 0
    else:
        current_streak = 1

        check_date = latest_date - timedelta(days=1)

        while check_date in study_dates:
            current_streak += 1
            check_date -= timedelta(days=1)

    return {
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "study_days": len(study_dates),
    }
