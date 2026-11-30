
import sqlite3

from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parent / "learning_platform.db"

connection = sqlite3.connect(DATABASE_PATH)

try:
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(assessments)")
    columns = [column[1] for column in cursor.fetchall()]

    if "created_at" not in columns:
        cursor.execute("""
            ALTER TABLE assessments
            ADD COLUMN created_at DATETIME
        """)

        # Existing records receive the current migration time.
        cursor.execute("""
            UPDATE assessments
            SET created_at = CURRENT_TIMESTAMP
            WHERE created_at IS NULL
        """)

        connection.commit()
        print("Successfully added created_at column.")
    else:
        print("created_at column already exists.")

finally:
    connection.close()