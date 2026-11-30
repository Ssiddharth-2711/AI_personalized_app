from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.models.question import Question


DATABASE_URL = "sqlite:///./learning_platform.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine)

db = SessionLocal()

questions = (
    db.query(Question)
    .order_by(Question.id)
    .all()
)

seen = set()
deleted = 0

for question in questions:

    key = (
        question.topic,
        question.question
    )

    if key in seen:
        db.delete(question)
        deleted += 1
    else:
        seen.add(key)

db.commit()

print("Duplicate questions removed:", deleted)
print("Total questions:", db.query(Question).count())

db.close()