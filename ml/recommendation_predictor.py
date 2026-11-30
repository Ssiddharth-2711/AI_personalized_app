import pickle
from pathlib import Path


# -----------------------------------
# Load trained ML model
# -----------------------------------

MODEL_PATH = (
    Path(__file__).resolve().parent
    / "models"
    / "recommendation_model.pkl"
)


with open(MODEL_PATH, "rb") as file:
    model_data = pickle.load(file)


model = model_data["model"]


# -----------------------------------
# Predict learning level
# -----------------------------------

def predict_learning_level(
    accuracy: float,
    total_questions: int,
    correct_answers: int,
    wrong_answers: int
):

    features = [[
        accuracy,
        total_questions,
        correct_answers,
        wrong_answers
    ]]

    prediction = model.predict(features)

    return prediction[0]


# -----------------------------------
# Test the model
# -----------------------------------

if __name__ == "__main__":

    result = predict_learning_level(
        accuracy=45,
        total_questions=10,
        correct_answers=4,
        wrong_answers=6
    )

    print("Predicted Learning Level:", result)