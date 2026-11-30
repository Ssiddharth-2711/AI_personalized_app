from sqlalchemy.orm import Session
from backend.models.assessment import Assessment


def get_user_performance(user_id: int, db: Session):

    assessments = (
        db.query(Assessment)
        .filter(Assessment.user_id == user_id)
        .all()
    )

    topic_data = {}

    for assessment in assessments:

        topic = assessment.topic

        if topic not in topic_data:
            topic_data[topic] = {
                "total_questions": 0,
                "correct_answers": 0
            }

        topic_data[topic]["total_questions"] += 1

        if assessment.score == 1.0:
            topic_data[topic]["correct_answers"] += 1

    performance = []

    for topic, data in topic_data.items():

        accuracy = (
            data["correct_answers"] /
            data["total_questions"]
        ) * 100

        if accuracy >= 80:
            level = "Strong"
        elif accuracy >= 60:
            level = "Average"
        else:
            level = "Weak"

        performance.append({
            "topic": topic,
            "total_questions": data["total_questions"],
            "correct_answers": data["correct_answers"],
            "accuracy": round(accuracy, 2),
            "level": level
        })

    return performance