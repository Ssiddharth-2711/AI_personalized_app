from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.models.assessment import Assessment


DATABASE_URL = "sqlite:///./learning_platform.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

db = SessionLocal()


# Sample student performance
students = [
    # user_id, topic, correct, total
    (1, "SVM", 4, 10),
    (2, "SVM", 7, 10),
    (3, "SVM", 9, 10),

    (1, "Decision Tree", 3, 10),
    (2, "Decision Tree", 6, 10),
    (3, "Decision Tree", 8, 10),

    (1, "KNN", 2, 10),
    (2, "KNN", 7, 10),
    (3, "KNN", 9, 10),
]


try:

    for user_id, topic, correct, total in students:

        for i in range(total):

            score = 1.0 if i < correct else 0.0

            assessment = Assessment(
                user_id=user_id,
                topic=topic,
                question=f"Training question {i + 1}",
                selected_answer="A",
                correct_answer="A" if score == 1.0 else "B",
                score=score
            )

            db.add(assessment)

    db.commit()

    print("Training data created successfully!")

finally:
    db.close()