from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

import pickle
from pathlib import Path

from backend.models.assessment import Assessment


# ==============================
# DATABASE
# ==============================

DATABASE_URL = "sqlite:///./learning_platform.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False
    }
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

db = SessionLocal()


# ==============================
# GET ASSESSMENT DATA
# ==============================

assessments = db.query(Assessment).all()

print(
    "Total assessment records:",
    len(assessments)
)


# ==============================
# GROUP BY USER + TOPIC
# ==============================

student_topic_data = {}


for assessment in assessments:

    key = (
        assessment.user_id,
        assessment.topic
    )

    if key not in student_topic_data:

        student_topic_data[key] = {
            "total": 0,
            "correct": 0
        }

    student_topic_data[key]["total"] += 1

    if assessment.score == 1.0:
        student_topic_data[key]["correct"] += 1


# ==============================
# CREATE ML DATASET
# ==============================

X = []
y = []


for key, data in student_topic_data.items():

    total = data["total"]
    correct = data["correct"]

    wrong = total - correct

    accuracy = (
        correct / total
    ) * 100


    # Learning level
    if accuracy >= 80:

        level = "Strong"

    elif accuracy >= 60:

        level = "Average"

    else:

        level = "Weak"


    X.append([
        accuracy,
        total,
        correct,
        wrong
    ])

    y.append(level)


print(
    "Training samples:",
    len(X)
)

print(
    "Learning levels:",
    set(y)
)


# ==============================
# CHECK DATA
# ==============================

if len(X) < 6:

    print(
        "Not enough data to train the model."
    )

    db.close()

    exit()


if len(set(y)) < 2:

    print(
        "Need at least two learning levels."
    )

    db.close()

    exit()


# ==============================
# TRAIN / TEST SPLIT
# ==============================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.30,
    random_state=42,
    stratify=y
)


# ==============================
# RANDOM FOREST
# ==============================

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)


model.fit(
    X_train,
    y_train
)


# ==============================
# EVALUATION
# ==============================

predictions = model.predict(X_test)


accuracy = accuracy_score(
    y_test,
    predictions
)


print(
    "\nModel Accuracy:",
    round(accuracy * 100, 2),
    "%"
)


print(
    "\nClassification Report:"
)

print(
    classification_report(
        y_test,
        predictions,
        zero_division=0
    )
)


# ==============================
# SAVE MODEL
# ==============================

model_path = (
    Path(__file__).resolve().parent.parent
    / "models"
    / "recommendation_model.pkl"
)


model_data = {
    "model": model
}


with open(
    model_path,
    "wb"
) as file:

    pickle.dump(
        model_data,
        file
    )


print(
    "\nModel saved to:"
)

print(
    model_path
)


db.close()