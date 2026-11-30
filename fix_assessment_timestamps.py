
from sqlalchemy import text

from backend.database.database import engine


with engine.begin() as connection:
    # Add a database-level default for future inserts.
    connection.execute(text("""
        CREATE TABLE assessments_new (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            topic VARCHAR NOT NULL,
            question VARCHAR NOT NULL,
            selected_answer VARCHAR NOT NULL,
            correct_answer VARCHAR NOT NULL,
            score FLOAT NOT NULL,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """))

    # Copy all existing data and fill missing timestamps.
    connection.execute(text("""
        INSERT INTO assessments_new (
            id, user_id, topic, question,
            selected_answer, correct_answer, score, created_at
        )
        SELECT
            id, user_id, topic, question,
            selected_answer, correct_answer, score,
            COALESCE(created_at, CURRENT_TIMESTAMP)
        FROM assessments
    """))

    connection.execute(text("DROP TABLE assessments"))
    connection.execute(text(
        "ALTER TABLE assessments_new RENAME TO assessments"
    ))

print("Assessment timestamps fixed.")
