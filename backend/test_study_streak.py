
from datetime import datetime

from backend.study_streak import calculate_streak


timestamps = [
    datetime(2026, 10, 12, 10, 0),
    datetime(2026, 10, 12, 15, 0),
    datetime(2026, 10, 13, 11, 0),
    datetime(2026, 10, 14, 9, 0),
]

result = calculate_streak(timestamps)

print(result)
