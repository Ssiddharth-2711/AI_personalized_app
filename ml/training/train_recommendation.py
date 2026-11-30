import random
import pickle
from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score


# -----------------------------------
# 1. Create sample training data
# -----------------------------------

random.seed(42)

data = []
labels = []

for _ in range(300):

    total_questions = random.randint(5, 30)
    correct_answers = random.randint(0, total_questions)

    accuracy = (
        correct_answers / total_questions
    ) * 100

    wrong_answers = total_questions - correct_answers

    # Training label
    if accuracy < 60:
        level = "Weak"
    elif accuracy < 80:
        level = "Average"
    else:
        level = "Strong"

    data.append([
        accuracy,
        total_questions,
        correct_answers,
        wrong_answers
    ])

    labels.append(level)


# -----------------------------------
# 2. Split training and testing data
# -----------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    data,
    labels,
    test_size=0.2,
    random_state=42,
    stratify=labels
)


# -----------------------------------
# 3. Create ML model
# -----------------------------------

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)


# -----------------------------------
# 4. Train model
# -----------------------------------

model.fit(X_train, y_train)


# -----------------------------------
# 5. Test model
# -----------------------------------

predictions = model.predict(X_test)

accuracy = accuracy_score(
    y_test,
    predictions
)

print("Model training completed!")
print("Test Accuracy:", round(accuracy * 100, 2), "%")


# -----------------------------------
# 6. Save model
# -----------------------------------

model_data = {
    "model": model,
    "features": [
        "accuracy",
        "total_questions",
        "correct_answers",
        "wrong_answers"
    ]
}


model_path = (
    Path(__file__).resolve().parents[1]
    / "models"
    / "recommendation_model.pkl"
)


with open(model_path, "wb") as file:
    pickle.dump(model_data, file)


print("Model saved successfully!")
print("Model path:", model_path)