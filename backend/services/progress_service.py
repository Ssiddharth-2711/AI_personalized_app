
from sqlalchemy.orm import Session
from sqlalchemy import asc

from backend.models.assessment import Assessment


def get_progress_history(user_id: int, db: Session):

    assessments = (
        db.query(Assessment)
        .filter(Assessment.user_id == user_id)
        .order_by(
            asc(Assessment.created_at),
            asc(Assessment.id)
        )
        .all()
    )

    topic_stats = {}
    history = []

    for assessment in assessments:

        topic = assessment.topic

        if topic not in topic_stats:
            topic_stats[topic] = {
                "total": 0,
                "correct": 0
            }

        topic_stats[topic]["total"] += 1

        if assessment.score == 1.0:
            topic_stats[topic]["correct"] += 1

        total = topic_stats[topic]["total"]
        correct = topic_stats[topic]["correct"]

        accuracy = round((correct / total) * 100, 2)

        history.append({
            "assessment_id": assessment.id,
            "topic": topic,
            "created_at": (
                assessment.created_at.isoformat()
                if assessment.created_at
                else None
            ),
            "score": assessment.score,
            "total_attempts": total,
            "correct_answers": correct,
            "accuracy": accuracy
        })

    return history


def get_progress_summary(user_id: int, db: Session):

    assessments = (
        db.query(Assessment)
        .filter(Assessment.user_id == user_id)
        .order_by(
            asc(Assessment.created_at),
            asc(Assessment.id)
        )
        .all()
    )

    topic_stats = {}

    for assessment in assessments:

        topic = assessment.topic

        if topic not in topic_stats:
            topic_stats[topic] = {
                "total_attempts": 0,
                "correct_answers": 0
            }

        topic_stats[topic]["total_attempts"] += 1

        if assessment.score == 1.0:
            topic_stats[topic]["correct_answers"] += 1

    summary = []

    for topic, stats in topic_stats.items():

        total = stats["total_attempts"]
        correct = stats["correct_answers"]

        accuracy = round((correct / total) * 100, 2)

        if accuracy < 40:
            level = "Weak"
        elif accuracy < 70:
            level = "Average"
        else:
            level = "Strong"

        summary.append({
            "topic": topic,
            "total_attempts": total,
            "correct_answers": correct,
            "wrong_answers": total - correct,
            "accuracy": accuracy,
            "level": level
        })

    summary.sort(key=lambda item: item["accuracy"])

    return {
        "user_id": user_id,
        "total_assessments": len(assessments),
        "topics": summary
    }


def get_overall_progress(user_id: int, db: Session):

    assessments = (
        db.query(Assessment)
        .filter(Assessment.user_id == user_id)
        .all()
    )

    if not assessments:
        return {
            "user_id": user_id,
            "total_attempts": 0,
            "correct_answers": 0,
            "wrong_answers": 0,
            "accuracy": 0,
            "topics_tracked": 0,
            "message": "No assessment data found."
        }

    total = len(assessments)

    correct = sum(
        1 for assessment in assessments
        if assessment.score == 1.0
    )

    wrong = total - correct

    accuracy = round((correct / total) * 100, 2)

    topics = {
        assessment.topic
        for assessment in assessments
    }

    return {
        "user_id": user_id,
        "total_attempts": total,
        "correct_answers": correct,
        "wrong_answers": wrong,
        "accuracy": accuracy,
        "topics_tracked": len(topics)
    }

